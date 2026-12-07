"""Optional LiteLLM callback and contextvars tracer for PACE token logging."""

from __future__ import annotations

import contextvars
import json
from pathlib import Path
from typing import Any

_ctx: contextvars.ContextVar[dict[str, Any]] = contextvars.ContextVar("pace_ctx", default={})


class trace:
    """Tag inference calls with item_id, agent, and round metadata.

    Example:
        with pace.trace(item_id="q17", agent="a2", round=1):
            ...
    """

    def __init__(self, **tags: Any) -> None:
        self.tags = tags
        self._tok: contextvars.Token[dict[str, Any]] | None = None

    def __enter__(self) -> "trace":
        self._tok = _ctx.set({**_ctx.get(), **self.tags})
        return self

    def __exit__(self, *exc: Any) -> None:
        if self._tok is not None:
            _ctx.reset(self._tok)


def _base_custom_logger() -> type:
    try:
        from litellm.integrations.custom_logger import CustomLogger  # type: ignore

        return CustomLogger
    except ImportError:
        return object


class PaceLogger(_base_custom_logger()):
    """Append per-call prompt and completion token usage to a PACE JSONL trace."""

    def __init__(self, path: str | Path = "pace_trace.jsonl") -> None:
        self.path = Path(path)

    def _write(self, response_obj: Any) -> None:
        usage = getattr(response_obj, "usage", None)
        if usage is None:
            return
        record = {
            **_ctx.get(),
            "prompt_tokens": getattr(usage, "prompt_tokens", None),
            "completion_tokens": getattr(usage, "completion_tokens", None),
        }
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record) + "\n")

    def log_success_event(self, kwargs: Any, response_obj: Any, start_time: Any, end_time: Any) -> None:
        self._write(response_obj)

    async def async_log_success_event(
        self, kwargs: Any, response_obj: Any, start_time: Any, end_time: Any
    ) -> None:
        self._write(response_obj)
