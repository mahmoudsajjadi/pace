"""Optional LiteLLM callback and contextvars tracer for PACE token logging.

    import litellm, pace
    from pace.integrations import PaceLogger

    litellm.callbacks = [PaceLogger("trace.jsonl")]
    with pace.trace(item_id="q17", system="mas"):
        with pace.trace(agent="a2", round=1):
            litellm.completion(model=..., messages=...)
    plan = pace.plan_from_df("trace.jsonl")

Every call becomes one JSONL row with the active tags and the usage the provider reported. A call whose response carries no usage is still
written (it is a call), with null token fields and ``usage_missing: true``; nothing is set to zero. ``reasoning_tokens`` and
``cached_prompt_tokens`` are copied from the provider's usage details when present; providers that follow the OpenAI convention already
include reasoning tokens in ``completion_tokens``, and ``pace.audit`` does not add them twice.

litellm is not imported at module import time unless it is installed; without it ``PaceLogger`` is a plain class whose ``log_*`` methods can
be called directly (this is how the offline tests drive it).

Tags reach the logger in three ways, in this order of precedence:
1. ``metadata={"pace": {...}}`` passed to the litellm call (``pace.trace(...).metadata()`` builds it); works across threads and processes;
2. the tags active when litellm invoked ``log_pre_api_call`` in the caller's context, stored by ``litellm_call_id``;
3. the tags active when the success or failure callback runs. litellm may run synchronous success callbacks on a worker thread, where context
   variables set by the caller are not visible, so rely on 1 or 2 for synchronous calls.
"""

from __future__ import annotations

import contextvars
import datetime as _dt
import json
import threading
from pathlib import Path
from typing import Any

_ctx: contextvars.ContextVar[dict[str, Any]] = contextvars.ContextVar("pace_ctx", default={})


class trace:
    """Tag inference calls with item_id, agent, and round metadata.

    Nested contexts merge, and the inner value wins for a repeated key; leaving a context restores the outer tags. Works as a context manager,
    an async context manager, and a decorator.

    Example:
        with pace.trace(item_id="q17", agent="a2", round=1):
            ...
    """

    def __init__(self, **tags: Any) -> None:
        self.tags = tags
        self._tokens: list[contextvars.Token[dict[str, Any]]] = []

    def __enter__(self) -> "trace":
        self._tokens.append(_ctx.set({**_ctx.get(), **self.tags}))
        return self

    def __exit__(self, *exc: Any) -> None:
        if self._tokens:
            _ctx.reset(self._tokens.pop())

    async def __aenter__(self) -> "trace":
        return self.__enter__()

    async def __aexit__(self, *exc: Any) -> None:
        self.__exit__(*exc)

    def __call__(self, func: Any) -> Any:
        import functools
        import inspect

        if inspect.iscoroutinefunction(func):
            @functools.wraps(func)
            async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
                async with trace(**self.tags):
                    return await func(*args, **kwargs)

            return async_wrapper

        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            with trace(**self.tags):
                return func(*args, **kwargs)

        return wrapper

    @staticmethod
    def current() -> dict[str, Any]:
        """The tags active in this context."""
        return dict(_ctx.get())

    def metadata(self, extra: dict[str, Any] | None = None) -> dict[str, Any]:
        """``metadata`` for a litellm call that carries the active tags plus this context's tags explicitly (safe across threads)."""
        return {**(extra or {}), "pace": {**_ctx.get(), **self.tags}}


def _base_custom_logger() -> type:
    try:
        from litellm.integrations.custom_logger import CustomLogger  # type: ignore

        return CustomLogger
    except ImportError:
        return object


_Base = _base_custom_logger()


def _get(obj: Any, key: str) -> Any:
    if obj is None:
        return None
    if isinstance(obj, dict):
        return obj.get(key)
    return getattr(obj, key, None)


def _num(value: Any) -> float | int | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return int(number) if number.is_integer() else number


def _seconds(start: Any, end: Any) -> float | None:
    try:
        if isinstance(start, _dt.datetime) and isinstance(end, _dt.datetime):
            return max(0.0, (end - start).total_seconds())
        if start is not None and end is not None:
            return max(0.0, float(end) - float(start))
    except (TypeError, ValueError):
        return None
    return None


class PaceLogger(_Base):  # type: ignore[misc, valid-type]
    """Append one PACE JSONL row per LiteLLM call: active tags, model, token usage (null when absent), latency and cost when reported."""

    def __init__(self, path: str | Path = "pace_trace.jsonl", **kwargs: Any) -> None:
        if _Base is not object:
            try:
                super().__init__(**kwargs)
            except TypeError:
                super().__init__()
        self.path = Path(path)
        self._lock = threading.Lock()
        self._pending: dict[str, dict[str, Any]] = {}

    # tag resolution
    def _tags(self, kwargs: Any) -> dict[str, Any]:
        tags = dict(_ctx.get())
        call_id = _get(kwargs, "litellm_call_id")
        if call_id is not None:
            with self._lock:
                tags.update(self._pending.pop(str(call_id), {}))
        params = _get(kwargs, "litellm_params") or {}
        for meta in (_get(params, "metadata"), _get(kwargs, "metadata")):
            explicit = _get(meta, "pace")
            if isinstance(explicit, dict):
                tags.update(explicit)
        return tags

    def log_pre_api_call(self, model: Any, messages: Any, kwargs: Any) -> None:
        call_id = _get(kwargs, "litellm_call_id")
        if call_id is not None and _ctx.get():
            with self._lock:
                self._pending[str(call_id)] = dict(_ctx.get())

    # record building
    def _record(self, kwargs: Any, response_obj: Any, start_time: Any, end_time: Any, status: str) -> dict[str, Any]:
        usage = _get(response_obj, "usage")
        completion_details = _get(usage, "completion_tokens_details")
        prompt_details = _get(usage, "prompt_tokens_details")
        record: dict[str, Any] = {
            **self._tags(kwargs),
            "model_id": _get(response_obj, "model") or _get(kwargs, "model"),
            "prompt_tokens": _num(_get(usage, "prompt_tokens")),
            "completion_tokens": _num(_get(usage, "completion_tokens")),
            "reasoning_tokens": _num(_get(completion_details, "reasoning_tokens")),
            "cached_prompt_tokens": _num(_get(prompt_details, "cached_tokens")),
            "latency_s": _seconds(start_time, end_time),
            "cost_usd": _num(_get(kwargs, "response_cost")),
            "status": status,
        }
        if usage is None:
            record["usage_missing"] = True
        return record

    def _write(self, record: dict[str, Any]) -> None:
        line = json.dumps(record, default=str) + "\n"
        with self._lock:
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(line)

    # litellm callback hooks
    def log_success_event(self, kwargs: Any, response_obj: Any, start_time: Any, end_time: Any) -> None:
        self._write(self._record(kwargs, response_obj, start_time, end_time, "success"))

    async def async_log_success_event(self, kwargs: Any, response_obj: Any, start_time: Any, end_time: Any) -> None:
        self._write(self._record(kwargs, response_obj, start_time, end_time, "success"))

    def log_failure_event(self, kwargs: Any, response_obj: Any, start_time: Any, end_time: Any) -> None:
        record = self._record(kwargs, response_obj, start_time, end_time, "failure")
        record["error"] = str(_get(kwargs, "exception") or "")[:500] or None
        self._write(record)

    async def async_log_failure_event(self, kwargs: Any, response_obj: Any, start_time: Any, end_time: Any) -> None:
        self.log_failure_event(kwargs, response_obj, start_time, end_time)
