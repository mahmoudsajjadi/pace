"""High-level Python API for Parity-Aware Compute Evaluation (PACE).

From existing experiment files to an appendix table in three lines::

    import pace
    result = pace.compare("mas_runs.csv", "sas_samples.jsonl", baseline_category="C")
    result.to_latex("pace_card.tex")

Functions:

``audit(data)``
    Normalize a run log (CSV path, JSONL path, JSON path, pandas DataFrame or list of dicts) into one row per call or sample, keep missing
    resources as ``None`` (never zero), and report which resource axes were recorded. Returns an :class:`AuditResult`.
``compare(mas, sas, ...)``
    Pair a multi-agent system (MAS) log with a single-agent sample (SAS) log on ``item_id``, average repeated trials within an item, check the
    requested baseline category (A, B, C or D) against the measured resources, and apply the PACE directional rule. Returns a
    :class:`ComparisonResult`. The earlier signature ``compare(mas_answers, sas_samples, gold, k)`` still works and returns the same dict as before.
``plan_baseline(agents, rounds, prompt_tokens, msg_tokens)`` or ``plan_baseline(audit_result)``
    Size a token-equated sample pool: ``k_tok = K*T + (T - 1)*K*(K - 1)*r`` with ``r = msg / (prompt + msg)``; ``pool_credit = ceil(k_tok)`` and
    ``pool_refute = floor(k_tok)``. From a measured log, ``k_tok`` is the mean tokens per item divided by the mean tokens of one first-round call.
``plan_from_df(log)`` and ``run_baseline(...)``
    Unchanged entry points (``plan_from_df`` now also accepts a path, a list of dicts or an :class:`AuditResult`, and no longer treats missing tokens as 0).

Only the standard library is required. pandas is imported lazily by ``to_frame`` and when a DataFrame is passed in.
"""

from __future__ import annotations

import csv
import json
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping

# pace/audit.py and pace/compare.py share their names with the functions below. Loading both submodules here, before pace/__init__.py binds
# pace.audit and pace.compare to the functions, keeps a later lazy `from .audit import ...` (as in the CLI) from replacing the function with the module.
from . import audit as _audit_module  # noqa: F401
from . import compare as _compare_module

__all__ = [
    "AuditResult",
    "BaselinePlan",
    "ComparisonResult",
    "RESOURCE_FIELDS",
    "audit",
    "compare",
    "plan_baseline",
    "plan_from_df",
    "run_baseline",
]

# ====================================================================================================
# Field normalization
# ====================================================================================================

RESOURCE_FIELDS = (
    "prompt_tokens",
    "completion_tokens",
    "reasoning_tokens",
    "cached_prompt_tokens",
    "cost_usd",
    "latency_s",
    "calls",
    "independent_samples",
    "tool_calls",
    "verifier_calls",
)
ID_FIELDS = ("item_id", "trial_id", "sample_id", "agent", "round", "model_id")
TEXT_FIELDS = ("answer", "gold")

ALIASES: dict[str, tuple[str, ...]] = {
    "item_id": ("item_id", "item", "id", "question_id", "problem_id", "instance_id", "doc_id"),
    "trial_id": ("trial_id", "trial", "run_id", "repeat"),
    "sample_id": ("sample_id", "sample", "sample_idx", "idx"),
    "agent": ("agent", "agent_id", "agent_name"),
    "round": ("round", "round_id"),
    "model_id": ("model_id", "model"),
    "correct": ("correct", "is_correct"),
    "answer": ("answer", "prediction", "extracted_answer"),
    "gold": ("gold", "target", "reference", "gold_answer"),
    "prompt_tokens": ("prompt_tokens", "input_tokens", "tokens_in"),
    "completion_tokens": ("completion_tokens", "output_tokens", "tokens_out"),
    "reasoning_tokens": ("reasoning_tokens", "thinking_tokens"),
    "cached_prompt_tokens": ("cached_prompt_tokens", "cached_tokens", "cache_read_input_tokens", "input_tokens_cache_read"),
    "total_tokens": ("total_tokens",),
    "cost_usd": ("cost_usd", "cost", "response_cost"),
    "latency_s": ("latency_s", "latency", "duration_s", "elapsed_s"),
    "calls": ("calls", "n_calls", "num_calls", "api_calls"),
    "independent_samples": ("independent_samples", "n_samples"),
    "tool_calls": ("tool_calls", "n_tool_calls"),
    "verifier_calls": ("verifier_calls", "n_verifier_calls"),
}

_MISSING_TEXT = {"", "none", "null", "nan", "na", "n/a", "missing"}
_TRUE = {"true", "yes", "y", "correct", "right", "c"}
_FALSE = {"false", "no", "n", "incorrect", "wrong", "i"}


def _is_missing(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, float) and math.isnan(value):
        return True
    if isinstance(value, str) and value.strip().lower() in _MISSING_TEXT:
        return True
    try:  # pandas.NA, numpy.nan and similar scalars
        return bool(value != value)  # noqa: PLR0124
    except (TypeError, ValueError):
        return False


def _number(value: Any, name: str) -> float | None:
    """A finite, nonnegative number, or None when the value is missing. Booleans count as 1 or 0 (a tool-call flag)."""
    if _is_missing(value):
        return None
    if isinstance(value, bool):
        return 1.0 if value else 0.0
    if isinstance(value, (list, tuple)):  # a list of tool calls, as some exporters write it
        return float(len(value))
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s must be a number, got %r" % (name, value)) from None
    if not math.isfinite(number) or number < 0:
        raise ValueError("%s must be a finite nonnegative number, got %r" % (name, value))
    return number


def _score(value: Any) -> float | None:
    """A credit in [0, 1]: booleans, 0/1, numbers in [0, 1], and the strings true/false, correct/incorrect, C/I (Inspect). Missing stays None."""
    if _is_missing(value):
        return None
    if isinstance(value, bool):
        return 1.0 if value else 0.0
    if isinstance(value, (int, float)):
        number = float(value)
    else:
        text = str(value).strip().lower()
        if text in _TRUE:
            return 1.0
        if text in _FALSE:
            return 0.0
        if text == "p":  # Inspect "partially correct"
            return 0.5
        try:
            number = float(text)
        except ValueError:
            raise ValueError("cannot read %r as a score; pass score=<column> for a numeric score in [0, 1]" % (value,)) from None
    if not 0.0 <= number <= 1.0:
        raise ValueError("scores must lie in [0, 1], got %r" % (value,))
    return number


def _text(value: Any) -> str | None:
    return None if _is_missing(value) else str(value).strip()


def _norm_answer(value: Any) -> str | None:
    text = _text(value)
    if text is None:
        return None
    return text.strip().strip("$ ").rstrip(".").replace(",", "").lower()


def _pick(row: Mapping[str, Any], canonical: str) -> tuple[bool, Any]:
    for key in ALIASES.get(canonical, (canonical,)):
        if key in row:
            return True, row[key]
    return False, None


def _load_records(data: Any) -> tuple[list[dict[str, Any]], str]:
    """Rows as dicts from a path, a DataFrame or an iterable of mappings, plus a short description of the source."""
    if isinstance(data, AuditResult):
        return [dict(r) for r in data.rows], data.source
    if isinstance(data, (str, Path)):
        path = Path(data)
        if not path.exists():
            raise FileNotFoundError(path)
        suffix = path.suffix.lower()
        if suffix in (".csv", ".tsv"):
            with path.open(newline="", encoding="utf-8-sig") as handle:
                return [dict(r) for r in csv.DictReader(handle, delimiter="\t" if suffix == ".tsv" else ",")], str(path)
        if suffix == ".eval" or (suffix == ".json" and _looks_like_inspect(path)):
            from .importers import inspect_rows

            return inspect_rows(path), str(path)
        text = path.read_text(encoding="utf-8").strip()
        if not text:
            return [], str(path)
        if suffix == ".jsonl":
            return [json.loads(line) for line in text.splitlines() if line.strip()], str(path)
        try:
            value = json.loads(text)
        except json.JSONDecodeError:
            return [json.loads(line) for line in text.splitlines() if line.strip()], str(path)
        if isinstance(value, dict):
            for key in ("rows", "records", "data", "samples"):
                if isinstance(value.get(key), list):
                    return [dict(r) for r in value[key]], str(path)
            return [value], str(path)
        return [dict(r) for r in value], str(path)
    if hasattr(data, "to_dict") and hasattr(data, "columns"):  # pandas DataFrame, without importing pandas
        return [dict(r) for r in data.to_dict(orient="records")], "DataFrame"
    if isinstance(data, Mapping):
        raise TypeError("pass a table (path, DataFrame or list of dicts), not a single mapping")
    rows = list(data)
    if not all(isinstance(r, Mapping) for r in rows):
        raise TypeError("each row must be a mapping (dict)")
    return [dict(r) for r in rows], "list of %d dicts" % len(rows)


def _looks_like_inspect(path: Path) -> bool:
    """True for an Inspect AI EvalLog written as JSON (it has "eval" and "samples" at the top level)."""
    try:
        with path.open(encoding="utf-8") as handle:
            head = handle.read(4096)
    except OSError:
        return False
    return head.lstrip().startswith("{") and '"eval"' in head and '"version"' in head


def _normalize(raw: Mapping[str, Any], index: int, score: str | None, reasoning_in_completion: bool | str, notes: set[str]) -> dict[str, Any]:
    row: dict[str, Any] = {}
    found, item = _pick(raw, "item_id")
    if not found or _is_missing(item):
        raise ValueError("row %d has no item_id (accepted names: %s)" % (index, ", ".join(ALIASES["item_id"])))
    row["item_id"] = str(item).strip()
    for name in ("trial_id", "sample_id", "agent", "model_id"):
        _, value = _pick(raw, name)
        row[name] = _text(value)
    _, rnd = _pick(raw, "round")
    rnd_value = _number(rnd, "round")
    row["round"] = int(rnd_value) if rnd_value is not None else None
    if score is not None:
        if score not in raw:
            raise ValueError("score column %r not found in row %d" % (score, index))
        row["correct"] = _score(raw[score])
    else:
        _, value = _pick(raw, "correct")
        row["correct"] = _score(value)
    for name in TEXT_FIELDS:
        _, value = _pick(raw, name)
        row[name] = _text(value)
    if row["correct"] is None and row["answer"] is not None and row["gold"] is not None:
        row["correct"] = 1.0 if _norm_answer(row["answer"]) == _norm_answer(row["gold"]) else 0.0
        notes.add("correct was derived from answer == gold (normalized) where no score was given")
    present: dict[str, bool] = {}
    for name in RESOURCE_FIELDS:
        has, value = _pick(raw, name)
        present[name] = has
        row[name] = _number(value, name)
    present["total_tokens"], total = _pick(raw, "total_tokens")
    total = _number(total, "total_tokens")
    p, c, r = row["prompt_tokens"], row["completion_tokens"], row["reasoning_tokens"]
    separate = False
    if reasoning_in_completion is False:
        separate = r is not None
    elif reasoning_in_completion == "auto" and r and total is not None and p is not None and c is not None:
        if abs(total - (p + c + r)) < 0.5 and abs(total - (p + c)) >= 0.5:
            separate = True
            notes.add("reasoning_tokens were reported separately from completion_tokens (total_tokens = prompt + completion + reasoning) and were added once")
    if r and not separate and reasoning_in_completion in (True, "auto"):
        notes.add("reasoning_tokens are treated as part of completion_tokens (the OpenAI usage convention, which other major providers also follow) and are not added again; "
                  "pass reasoning_in_completion=False if your provider reports them separately")
    row["total_tokens"] = None if (p is None or c is None or (separate and r is None)) else p + c + (r if separate else 0.0)
    row["_present"] = present
    return row


@dataclass
class AuditResult:
    """A normalized run log with explicit reporting of which resources were and were not recorded.

    ``rows``: one dict per input row with the canonical fields (missing values are ``None``).
    ``items``: per-item aggregates; a resource is summed within a trial only when every row of that trial recorded it, then averaged over trials.
    ``missing_resources``: for each resource axis, how many rows recorded it and its status (``complete``, ``partial`` or ``not recorded``).
    """

    rows: list[dict[str, Any]]
    items: dict[str, dict[str, Any]]
    missing_resources: dict[str, dict[str, Any]]
    notes: list[str] = field(default_factory=list)
    source: str = ""
    duplicates_dropped: int = 0

    @property
    def n_rows(self) -> int:
        return len(self.rows)

    @property
    def n_items(self) -> int:
        return len(self.items)

    @property
    def recorded_axes(self) -> list[str]:
        return [k for k, v in self.missing_resources.items() if v["status"] != "not recorded"]

    def per_item_mean(self, axis: str) -> tuple[float | None, int]:
        """Mean of a per-item resource over the items that recorded it fully, and the number of such items."""
        values = [v[axis] for v in self.items.values() if v.get(axis) is not None]
        return (sum(values) / len(values) if values else None), len(values)

    def accuracy(self) -> tuple[float | None, int]:
        values = [v["score"] for v in self.items.values() if v.get("score") is not None]
        return (sum(values) / len(values) if values else None), len(values)

    def summary(self) -> str:
        acc, n_scored = self.accuracy()
        trials = sorted({str(r["trial_id"]) for r in self.rows if r.get("trial_id") is not None})
        models = sorted({str(r["model_id"]) for r in self.rows if r.get("model_id") is not None})
        lines = [
            "PACE audit of %s: %d rows, %d items%s%s." % (
                self.source or "log", self.n_rows, self.n_items,
                (", %d trials" % len(trials)) if trials else "",
                (", models: %s" % ", ".join(models)) if models else ""),
            "Accuracy: %s over %d scored items." % (_fmt(acc), n_scored) if acc is not None else "Accuracy: no scored rows.",
        ]
        for axis in ("total_tokens",) + RESOURCE_FIELDS:
            info = self.missing_resources.get(axis)
            if info is None:
                continue
            mean, n = self.per_item_mean(axis)
            if info["status"] == "not recorded":
                lines.append("  %-22s not recorded (left missing, not set to zero)" % axis)
            else:
                lines.append("  %-22s %s per item over %d of %d items (%s: %d of %d call rows)" % (
                    axis, _fmt(mean, 2), n, self.n_items, info["status"], info["present_rows"], info["present_rows"] + info["missing_rows"]))
        if self.duplicates_dropped:
            lines.append("Dropped %d exact duplicate rows." % self.duplicates_dropped)
        lines.extend("Note: %s." % n.rstrip(".") for n in self.notes)
        return "\n".join(lines)

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": "pace-audit/v1",
            "source": self.source,
            "n_rows": self.n_rows,
            "n_items": self.n_items,
            "missing_resources": self.missing_resources,
            "duplicates_dropped": self.duplicates_dropped,
            "notes": self.notes,
            "items": self.items,
            "rows": [{k: v for k, v in r.items() if not k.startswith("_")} for r in self.rows],
        }

    def to_json(self, path: str | Path | None = None, indent: int = 2) -> str:
        text = json.dumps(self.to_dict(), indent=indent, sort_keys=False)
        if path is not None:
            Path(path).write_text(text + "\n", encoding="utf-8")
        return text

    def to_frame(self, level: str = "rows") -> Any:
        """A pandas DataFrame of the rows (``level="rows"``) or of the per-item aggregates (``level="items"``). Needs pandas."""
        pd = _pandas()
        if level == "items":
            return pd.DataFrame([{"item_id": k, **v} for k, v in self.items.items()])
        if level != "rows":
            raise ValueError("level must be 'rows' or 'items'")
        return pd.DataFrame([{k: v for k, v in r.items() if not k.startswith("_")} for r in self.rows])


def _pandas() -> Any:
    try:
        import pandas as pd
    except ImportError:
        raise ImportError("to_frame() needs pandas: pip install pandas (or pip install 'pace-eval[pandas]')") from None
    return pd


def _fmt(value: Any, digits: int = 3) -> str:
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "n/a"
    return ("%." + str(digits) + "f") % value


def _trial_key(row: Mapping[str, Any]) -> str:
    return "" if row.get("trial_id") is None else str(row["trial_id"])


def _calls_only(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [r for r in rows if not r.get("_result")]


def _trial_credit(rows: list[dict[str, Any]]) -> float | None:
    """Credit of one trial of one item: the mean score of its result rows when it has any (final answers, as pace.log_result writes them),
    else the mean score of the scored rows in the trial's last round (rows without a round count as one round)."""
    results = [r["correct"] for r in rows if r.get("_result") and r.get("correct") is not None]
    if results:
        return sum(results) / len(results)
    scored = [r for r in rows if r.get("correct") is not None]
    if not scored:
        return None
    last = max((r["round"] if r.get("round") is not None else 0) for r in scored)
    final = [r for r in scored if (r["round"] if r.get("round") is not None else 0) == last]
    return sum(r["correct"] for r in final) / len(final)


def _sum_or_none(rows: list[dict[str, Any]], axis: str) -> float | None:
    values = [r.get(axis) for r in rows]
    if not values or any(v is None for v in values):
        return None
    return float(sum(values))


def _aggregate_items(rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    by_item: dict[str, dict[str, list[dict[str, Any]]]] = defaultdict(lambda: defaultdict(list))
    for r in rows:
        by_item[r["item_id"]][_trial_key(r)].append(r)
    items: dict[str, dict[str, Any]] = {}
    for item, trials in by_item.items():
        entry: dict[str, Any] = {"n_trials": len(trials), "n_rows": sum(len(t) for t in trials.values())}
        credits = [c for c in (_trial_credit(t) for t in trials.values()) if c is not None]
        entry["score"] = sum(credits) / len(credits) if credits else None
        for axis in ("total_tokens",) + RESOURCE_FIELDS:
            per_trial = [_sum_or_none(_calls_only(t), axis) for t in trials.values()]
            entry[axis] = None if any(v is None for v in per_trial) else sum(per_trial) / len(per_trial)
        items[item] = entry
    return items


def audit(
    data: Any,
    *,
    score: str | None = None,
    reasoning_in_completion: bool | str = "auto",
    rows_are_calls: bool | None = None,
    drop_duplicates: bool = True,
) -> AuditResult:
    """Normalize a run log and report its resources, keeping missing values as ``None``.

    Args:
        data: a CSV, TSV, JSONL or JSON path (an Inspect AI ``.json`` or ``.eval`` log is detected), a pandas DataFrame, or a list of dicts.
        score: name of the column that holds the score (default: ``correct`` or ``is_correct``; values in [0, 1], booleans, or C/I).
        reasoning_in_completion: ``True`` when ``completion_tokens`` already include ``reasoning_tokens`` (the OpenAI usage convention, which other major providers also follow),
            ``False`` when the provider reports them separately, ``"auto"`` (default) to decide per row from ``total_tokens`` when it is present
            and otherwise assume they are included. Reasoning tokens are never counted twice.
        rows_are_calls: whether each row is one model call. ``None`` (default): when no row has a ``calls`` field, each row is counted as one
            call and a note says so; ``False`` leaves ``calls`` missing.
        drop_duplicates: drop rows that repeat an earlier row exactly (same item, trial, sample, agent, round and values).
    """
    if reasoning_in_completion not in (True, False, "auto"):
        raise ValueError("reasoning_in_completion must be True, False or 'auto'")
    raw_rows, source = _load_records(data)
    if not raw_rows:
        raise ValueError("no rows found in %s" % source)
    notes: set[str] = set()
    rows = [_normalize(r, i, score, reasoning_in_completion, notes) for i, r in enumerate(raw_rows)]

    dropped = 0
    if drop_duplicates:
        seen: set[str] = set()
        kept = []
        for r in rows:
            key = json.dumps({k: v for k, v in r.items() if not k.startswith("_")}, sort_keys=True, default=str)
            if key in seen:
                dropped += 1
                continue
            seen.add(key)
            kept.append(r)
        rows = kept

    # In a log whose rows carry resource fields, a row with no resource field at all is a result row (a final answer, as pace.log_result writes
    # it): it sets the item's score and is not a call. A call whose usage was lost still has its token fields (null), so it stays a call.
    any_resource = any(any(r["_present"].values()) for r in rows)
    for r in rows:
        r["_result"] = any_resource and not any(r["_present"].values())
    n_result = sum(1 for r in rows if r["_result"])
    if n_result:
        notes.add("%d rows carry a score but no resource field (final-answer rows, as pace.log_result writes them); they set the item's score "
                  "and are not counted as calls" % n_result)
    call_rows = _calls_only(rows)

    any_calls = any(r["_present"]["calls"] for r in call_rows)
    if rows_are_calls is None:
        rows_are_calls = not any_calls
    if rows_are_calls and not any_calls:
        for r in call_rows:
            r["calls"] = 1.0
        notes.add("no calls column was given, so each row is counted as one model call (pass rows_are_calls=False if rows are item-level totals)")

    missing: dict[str, dict[str, Any]] = {}
    for axis in ("total_tokens",) + RESOURCE_FIELDS:
        present = sum(1 for r in call_rows if r.get(axis) is not None)
        status = "complete" if present == len(call_rows) else ("not recorded" if present == 0 else "partial")
        missing[axis] = {"present_rows": present, "missing_rows": len(call_rows) - present, "status": status}
    return AuditResult(rows=rows, items=_aggregate_items(rows), missing_resources=missing, notes=sorted(notes), source=source,
                       duplicates_dropped=dropped)


# ====================================================================================================
# Baseline sizing
# ====================================================================================================


@dataclass(frozen=True)
class BaselinePlan:
    """Directional token-equated single-agent sample pool plan."""

    k_tok: float
    r: float
    pool_credit: int  # ceil(k_tok): >= MAS token budget (win credits coordination)
    pool_refute: int  # floor(k_tok): <= MAS token budget (tie/loss rules out gain)
    mas_tokens: float
    source: str = "formula"  # "formula" (from K, T and message sizes) or "measured" (from a log)
    n_items: int | None = None  # items used when measured
    excluded_items: int = 0  # items left out because a token count was missing


def _pools(k_tok: float) -> tuple[int, int]:
    # Round away floating-point noise first, so that an exact integer budget such as 8.000000000000002 gives 8 and 8, not 9 and 8.
    k = round(k_tok, 9)
    return math.ceil(k), math.floor(k)


def plan_baseline(
    agents: Any,
    rounds: int | None = None,
    prompt_tokens: float | None = None,
    msg_tokens: float | None = None,
) -> BaselinePlan:
    """Compute token-equated pool size under previous-round all-to-all message passing.

    Formula: k_tok = K*T + (T - 1)*K*(K - 1)*r, where r = msg_tokens / (prompt_tokens + msg_tokens).
    Pass an :class:`AuditResult` (or any log accepted by :func:`audit`) as the only argument to size the pool from measured tokens instead.
    """
    if not isinstance(agents, (int, float)) or isinstance(agents, bool):
        if rounds is not None or prompt_tokens is not None or msg_tokens is not None:
            raise TypeError("pass either a log alone or agents, rounds, prompt_tokens and msg_tokens")
        return _plan_from_audit(agents if isinstance(agents, AuditResult) else audit(agents))
    if rounds is None or prompt_tokens is None or msg_tokens is None:
        raise TypeError("plan_baseline needs agents, rounds, prompt_tokens and msg_tokens")
    if agents < 1 or rounds < 1:
        raise ValueError("agents and rounds must be >= 1")
    if prompt_tokens <= 0 or msg_tokens < 0:
        raise ValueError("prompt_tokens must be > 0 and msg_tokens >= 0")

    k_val, t_val = int(agents), int(rounds)
    denom = float(prompt_tokens) + float(msg_tokens)
    r = float(msg_tokens) / denom
    k_tok = k_val * t_val + (t_val - 1) * k_val * (k_val - 1) * r
    credit, refute = _pools(k_tok)
    return BaselinePlan(
        k_tok=k_tok,
        r=r,
        pool_credit=credit,
        pool_refute=refute,
        mas_tokens=k_tok * denom,
    )


def _plan_from_audit(result: AuditResult) -> BaselinePlan:
    rows = _calls_only(result.rows)
    if not any(r.get("round") is not None for r in rows):
        raise ValueError("sizing from a log needs a round column, to tell the independent first-round calls from the later ones")
    groups: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        groups[(r["item_id"], _trial_key(r))].append(r)
    item_totals, first_calls, excluded = [], [], set()
    for (item, _), group in groups.items():
        if any(r.get("total_tokens") is None or r.get("round") is None for r in group):
            excluded.add(item)
            continue
        item_totals.append(sum(r["total_tokens"] for r in group))
        first = min(r["round"] for r in group)
        first_calls.extend(r["total_tokens"] for r in group if r["round"] == first)
    if not item_totals:
        raise ValueError("no item has token counts on every row, so k_tok cannot be measured")
    per_sample = sum(first_calls) / len(first_calls)
    if per_sample <= 0:
        raise ValueError("Mean first-round tokens per sample must be > 0")
    mean_item_tokens = sum(item_totals) / len(item_totals)
    k_tok = mean_item_tokens / per_sample
    credit, refute = _pools(k_tok)
    return BaselinePlan(k_tok=k_tok, r=float("nan"), pool_credit=credit, pool_refute=refute, mas_tokens=mean_item_tokens, source="measured",
                        n_items=len({i for i, _ in groups} - excluded), excluded_items=len(excluded))


def plan_from_df(mas_df: Any) -> BaselinePlan:
    """Estimate k_tok directly from measured multi-agent call logs.

    Expected columns: item_id, round, prompt_tokens, completion_tokens. Accepts a DataFrame, a path, a list of dicts or an AuditResult.
    k_tok is the mean tokens per item (per trial when trial_id is present) divided by the mean tokens of one first-round call. Items with a
    missing token count are left out and counted in ``excluded_items``; missing counts are never read as zero.
    """
    if hasattr(mas_df, "columns"):
        required = {"item_id", "round", "prompt_tokens", "completion_tokens"}
        missing = required - set(mas_df.columns)
        if missing:
            raise ValueError(f"mas_df is missing required columns: {sorted(missing)}")
    return _plan_from_audit(mas_df if isinstance(mas_df, AuditResult) else audit(mas_df))


def run_baseline(
    items: Iterable[tuple[Any, str]],
    plan: BaselinePlan,
    complete: Callable[[str, float], tuple[str, dict[str, Any]]],
    extract: Callable[[str], Any],
    *,
    temperature: float = 0.7,
    which: str = "credit",
) -> Any:
    """Run an independent single-agent sampling pool sized to plan.pool_credit or plan.pool_refute."""
    import pandas as pd

    if which not in {"credit", "refute"}:
        raise ValueError("which must be 'credit' or 'refute'")
    k = plan.pool_credit if which == "credit" else plan.pool_refute
    rows = []
    for item_id, prompt in items:
        for sample_idx in range(k):
            text, usage = complete(prompt, temperature)
            rows.append(
                {
                    "item_id": item_id,
                    "sample": sample_idx,
                    "answer": extract(text),
                    "prompt_tokens": usage.get("prompt_tokens"),
                    "completion_tokens": usage.get("completion_tokens"),
                }
            )
    return pd.DataFrame(rows)


# ====================================================================================================
# Comparison
# ====================================================================================================

CATEGORIES = ("A", "B", "C", "D")
MATCHED_RESOURCES = {"tokens": "total_tokens", "reasoning_tokens": "reasoning_tokens", "calls": "calls", "cost_usd": "cost_usd"}
_AXES = (("total_tokens", "Tokens", 0), ("reasoning_tokens", "Reasoning tokens", 0), ("calls", "Calls", 2),
         ("cost_usd", "Cost (USD)", 4), ("latency_s", "Latency (s), summed", 2), ("tool_calls", "Tool calls", 2),
         ("verifier_calls", "Verifier calls", 2))


@dataclass
class ComparisonResult:
    """Paired MAS versus SAS comparison with the PACE directional verdict and an explicit scope statement."""

    shared_items: int
    accuracy_mas: float | None
    accuracy_sas: float | None
    delta: float | None
    ci: tuple[float | None, float | None]
    ci_method: str
    resources: dict[str, dict[str, Any]]
    ratios: dict[str, float | None]
    verdict: dict[str, str]
    category: dict[str, Any]
    scope: str
    issues: list[str]
    parameters: dict[str, Any]
    items: list[dict[str, Any]]

    @property
    def resource_matched(self) -> bool:
        return self.scope == "resource-matched comparison"

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": "pace-comparison/v1",
            "shared_items": self.shared_items,
            "accuracy": {"mas": self.accuracy_mas, "sas": self.accuracy_sas, "delta": self.delta, "ci_low": self.ci[0], "ci_high": self.ci[1],
                         "method": self.ci_method},
            "resources": self.resources,
            "ratios": self.ratios,
            "verdict": self.verdict,
            "category": self.category,
            "scope": self.scope,
            "issues": self.issues,
            "parameters": self.parameters,
            "items": self.items,
        }

    def to_json(self, path: str | Path | None = None, indent: int = 2) -> str:
        text = json.dumps(self.to_dict(), indent=indent)
        if path is not None:
            Path(path).write_text(text + "\n", encoding="utf-8")
        return text

    def to_frame(self) -> Any:
        """Per-item pairs (MAS credit, SAS credit, difference and resources) as a pandas DataFrame. Needs pandas."""
        return _pandas().DataFrame(self.items)

    def summary(self) -> str:
        lines = [
            "PACE comparison (%s): %d paired items." % (self.scope, self.shared_items),
            "Accuracy MAS %s, SAS %s, gap %s [%s, %s] (%s)." % (_fmt(self.accuracy_mas), _fmt(self.accuracy_sas), _fmt(self.delta),
                                                              _fmt(self.ci[0]), _fmt(self.ci[1]), self.ci_method),
            "Baseline category: %s." % self.category["label"],
            "Token ratio MAS/SAS: %s." % _fmt(self.ratios.get("total_tokens"), 2),
            "Verdict: %s. %s." % (self.verdict["label"], self.verdict["reason"].rstrip(".")),
        ]
        lines.extend("Issue: %s." % i.rstrip(".") for i in self.issues)
        return "\n".join(lines)

    def to_latex(self, path: str | Path | None = None, *, caption: str | None = None, label: str = "tab:pace-card", wide: bool = False) -> str:
        """A booktabs PACE Evaluation Card (needs \\usepackage{booktabs}). Missing resources print as n/r (not recorded).

        The default ``table`` fits one column of the ICML and NeurIPS templates; ``wide=True`` uses ``table*`` (full text width).
        """
        tex = _card_latex(self, caption, label, wide)
        if path is not None:
            Path(path).write_text(tex, encoding="utf-8", newline="\n")
        return tex

    def methods_text(self) -> str:
        """A LaTeX paragraph for the methods or appendix that states what was matched and what the comparison can and cannot support."""
        return _methods_text(self)


def _tex(text: Any) -> str:
    out = str(text)
    for a, b in (("\\", "\\textbackslash{}"), ("&", "\\&"), ("%", "\\%"), ("$", "\\$"), ("#", "\\#"), ("_", "\\_"), ("{", "\\{"), ("}", "\\}"),
                 ("~", "\\textasciitilde{}"), ("^", "\\textasciicircum{}")):
        if a == "\\":
            out = out.replace(a, "\x00")
        else:
            out = out.replace(a, b)
    return out.replace("\x00", "\\textbackslash{}")


def _num_tex(value: Any, digits: int = 3) -> str:
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return "n/r"
    return "$%s$" % (("%." + str(digits) + "f") % value)


def _card_latex(res: ComparisonResult, caption: str | None, label: str, wide: bool = False) -> str:
    from . import __version__

    m, s = res.resources["mas"], res.resources["sas"]
    env = "table*" if wide else "table"
    span = lambda text: "\\multicolumn{2}{l}{%s}" % text  # noqa: E731
    lo, hi = res.ci
    default_caption = ("PACE Evaluation Card (%s). Resources are means per item. Accuracy gap with a 95\\%% interval (%s). "
                       "n/r: not recorded in the logs (not zero)." % (_tex(res.scope), _tex(res.ci_method)))
    lines = [
        "%% PACE Evaluation Card, pace-eval %s. Requires \\usepackage{booktabs}." % __version__,
        "\\begin{%s}[t]" % env,
        "\\centering",
        "\\footnotesize",
        "\\setlength{\\tabcolsep}{4pt}",
        "\\caption{%s}" % (caption or default_caption),
        "\\label{%s}" % label,
        "\\begin{tabular}{@{}lll@{}}",
        "\\toprule",
        "Field & MAS & SAS baseline \\\\",
        "\\midrule",
        "Baseline category & %s \\\\" % span(_tex(res.category["label"])),
        "Paired items & %s \\\\" % span("%d (unpaired: %d MAS, %d SAS)" % (res.shared_items, res.parameters["unmatched_mas"], res.parameters["unmatched_sas"])),
        "Trials & %s & %s \\\\" % (_num_tex(m.get("trials_per_item"), 2), _num_tex(s.get("trials_per_item"), 2)),
        "Samples & n/a & %s \\\\" % _tex(s.get("samples_short", "n/r")),
        "Aggregation & %s & %s \\\\" % (_tex(m.get("aggregation", "")), _tex(s.get("aggregation", ""))),
        "Accuracy & %s & %s \\\\" % (_num_tex(res.accuracy_mas), _num_tex(res.accuracy_sas)),
    ]
    for axis, name, digits in _AXES:
        lines.append("%s & %s & %s \\\\" % (_tex(name), _num_tex(m.get(axis), digits), _num_tex(s.get(axis), digits)))
    lines += [
        "\\midrule",
        "Token ratio (MAS/SAS) & %s \\\\" % span(_num_tex(res.ratios.get("total_tokens"), 2)),
        "Accuracy gap (MAS $-$ SAS) & %s \\\\" % span("%s [%s, %s]" % (_num_tex(res.delta), _num_tex(lo), _num_tex(hi))),
        "Verdict & %s \\\\" % span("\\textsc{%s}" % _tex(res.verdict["label"].lower())),
        "\\bottomrule",
        "\\end{tabular}",
        "\\end{%s}" % env,
        "",
    ]
    return "\n".join(lines)


_SHORT = {"total_tokens": "tokens", "reasoning_tokens": "reasoning tokens", "calls": "calls", "cost_usd": "cost", "latency_s": "latency",
          "tool_calls": "tool calls", "verifier_calls": "verifier calls"}


def _prose(text: str) -> str:
    """Escape a reason for LaTeX prose and set negative numbers in math mode, so the minus sign is not typeset as a hyphen."""
    import re

    return re.sub(r"(?<![\w.])-(\d)", r"$-$\1", _tex(text)).rstrip(".")


def _methods_text(res: ComparisonResult) -> str:
    p = res.parameters
    cat = res.category
    s = res.resources["sas"]
    sentences = []
    sentences.append(
        "We compared the multi-agent system (MAS) with a single-agent baseline (SAS) following the PACE protocol \\citep{sajjadi2026more}, "
        "pairing the two arms on %d items present in both logs; repeated trials of an item were averaged within the item, so each item counts once." % res.shared_items)
    sentences.append("The baseline aggregates %s by %s." % (_tex(s.get("samples_per_item_label", "the logged samples")), _tex(s.get("aggregation_detail", "the logged scores"))))
    if res.resource_matched:
        sentences.append("The comparison is resource-matched (Category %s): %s." % (cat["supported"], _prose(cat["reason"])))
    else:
        sentences.append("This is a retrospective accounting audit, not a resource-matched comparison: %s." % _prose(cat["reason"]))
    if res.ratios.get("total_tokens") is not None:
        sentences.append("Measured tokens per item were %s for the MAS and %s for the SAS." % (
            _fmt(res.resources["mas"].get("total_tokens"), 0), _fmt(s.get("total_tokens"), 0)))
    else:
        sentences.append("Token counts were not available for every paired item of both arms, so token parity could not be assessed.")
    missing = [_SHORT[axis] for axis, _, _ in _AXES if res.resources["mas"].get(axis) is None and s.get(axis) is None and axis != "total_tokens"]
    if missing:
        sentences.append("Not recorded in either log, and reported as missing rather than zero: %s." % ", ".join(missing))
    sentences.append(
        "The accuracy difference (MAS minus SAS) is %s with a 95\\%% interval of [%s, %s] (%s)." % (
            _num_tex(res.delta), _num_tex(res.ci[0]), _num_tex(res.ci[1]), _tex(res.ci_method)))
    sentences.append(
        "Under the PACE directional rule (parity tolerance %.2f, smallest advantage of interest %.3f, at least %d paired items) the verdict is %s: %s." % (
            p["tol"], p["margin"], p["min_items"], res.verdict["label"], _prose(res.verdict["reason"])))
    if not res.resource_matched:
        sentences.append("Because no resource was verified as matched, this difference should not be read as evidence for or against coordination at equal compute.")
    for issue in res.issues:
        sentences.append("Data note: %s." % _prose(issue))
    return "% PACE methods text (pace-eval). Requires the sajjadi2026more BibTeX entry.\n" + " ".join(sentences) + "\n"


def _vote_credit(answers: list[str], gold: str | None) -> float | None:
    """Plurality vote over normalized answers; a tie between the top answers gives the fraction of tied answers that are correct."""
    answers = [a for a in answers if a is not None]
    if not answers or gold is None:
        return None
    counts = Counter(answers)
    top = max(counts.values())
    tied = [a for a, c in counts.items() if c == top]
    return sum(1.0 for a in tied if a == gold) / len(tied)


def _sas_items(result: AuditResult, k: int | None, reducer: str, gold: Mapping[Any, Any] | None, issues: list[str]) -> tuple[dict[str, dict[str, Any]], str]:
    """Per-item SAS credit and resources over the first k distinct samples of each trial."""
    by: dict[str, dict[str, list[dict[str, Any]]]] = defaultdict(lambda: defaultdict(list))
    sample_rows = _calls_only(result.rows)
    for r in sample_rows:
        by[r["item_id"]][_trial_key(r)].append(r)
    have_answers = all(r.get("answer") is not None for r in sample_rows)
    gold_map = {str(key): _norm_answer(v) for key, v in (gold or {}).items()}
    have_gold = all((r.get("gold") is not None) or (r["item_id"] in gold_map) for r in sample_rows)
    if reducer == "auto":
        reducer = "vote" if have_answers and have_gold else "mean"
        if reducer == "mean":
            issues.append("the SAS log has no extracted answers with gold labels, so its credit is the mean score of its samples "
                          "(the expected accuracy of one sample), not a plurality vote")
    if reducer == "vote" and not (have_answers and have_gold):
        raise ValueError("sas_reducer='vote' needs an answer for every SAS row and a gold label (column or gold= mapping)")
    duplicate_samples = short_items = 0
    out: dict[str, dict[str, Any]] = {}
    for item, trials in by.items():
        credits, trial_rows, sizes = [], [], []
        for rows in trials.values():
            distinct, seen = [], set()
            for r in rows:
                key = r.get("sample_id")
                if key is not None:
                    if key in seen:
                        duplicate_samples += 1
                        continue
                    seen.add(key)
                distinct.append(r)
            if k is not None:
                if len(distinct) < k:
                    short_items += 1
                    continue
                distinct = distinct[:k]
            sizes.append(len(distinct))
            trial_rows.append(distinct)
            if reducer == "vote":
                g = gold_map.get(item) or _norm_answer(next((r["gold"] for r in distinct if r.get("gold") is not None), None))
                credits.append(_vote_credit([_norm_answer(r["answer"]) for r in distinct], g))
            else:
                scored = [r["correct"] for r in distinct if r.get("correct") is not None]
                credits.append(sum(scored) / len(scored) if scored else None)
        credits = [c for c in credits if c is not None]
        if not credits:
            continue
        entry = {"score": sum(credits) / len(credits), "n_trials": len(trial_rows), "samples": sum(sizes) / len(sizes)}
        for axis in ("total_tokens",) + RESOURCE_FIELDS:
            per_trial = [_sum_or_none(t, axis) for t in trial_rows]
            entry[axis] = None if any(v is None for v in per_trial) else sum(per_trial) / len(per_trial)
        out[item] = entry
    if duplicate_samples:
        issues.append("%d SAS rows repeated a sample_id already seen for the same item and trial and were not counted again" % duplicate_samples)
    if short_items:
        issues.append("%d SAS item trials had fewer than k=%d samples and were left out" % (short_items, k))
    return out, reducer


def _arm_resources(items: dict[str, dict[str, Any]], shared: list[str]) -> dict[str, Any]:
    res: dict[str, Any] = {}
    for axis in ("total_tokens",) + RESOURCE_FIELDS:
        values = [items[i].get(axis) for i in shared]
        complete = [v for v in values if v is not None]
        res[axis] = sum(complete) / len(complete) if complete and len(complete) == len(values) else None
        res[axis + "_coverage"] = len(complete)
    res["trials_per_item"] = sum(items[i]["n_trials"] for i in shared) / len(shared) if shared else None
    return res


def _bootstrap(diffs: list[float], n_boot: int, seed: int) -> tuple[float, float]:
    rng = random.Random(seed)
    n = len(diffs)
    boots = sorted(sum(rng.choice(diffs) for _ in range(n)) / n for _ in range(n_boot))
    return boots[int(0.025 * n_boot)], boots[min(n_boot - 1, int(0.975 * n_boot))]


def _check_category(requested: str | None, mas_res: dict[str, Any], sas_res: dict[str, Any], sas_items: dict[str, dict[str, Any]], shared: list[str],
                    matched_resource: str, tol: float) -> dict[str, Any]:
    samples = [sas_items[i]["samples"] for i in shared]
    min_samples = min(samples) if samples else 0
    axis = MATCHED_RESOURCES[matched_resource]
    m, s = mas_res.get(axis), sas_res.get(axis)
    ratio = (m / s) if (m is not None and s not in (None, 0)) else None
    matched = ratio is not None and 1 / (1 + tol) <= ratio <= 1 + tol
    checks = {
        "samples_per_item_min": min_samples,
        "matched_resource": matched_resource,
        "matched_ratio_mas_over_sas": ratio,
        "matched_within_tolerance": matched,
        "tolerance": tol,
    }
    if min_samples <= 1:
        supported = "A"
        reason = "the baseline uses one sample per item (a single pass), which confounds coordination with sample count and compute"
    elif matched:
        supported = "C"
        reason = "%s per item were measured on both arms and match within %.0f%% (MAS/SAS ratio %.2f)" % (matched_resource.replace("_", " "), 100 * tol, ratio)
    else:
        supported = "B"
        if ratio is None:
            reason = "%s were not recorded on every paired item of both arms, so no resource is verified as matched" % matched_resource.replace("_", " ")
        else:
            reason = "the baseline aggregates independent samples, but %s differ beyond the %.0f%% tolerance (MAS/SAS ratio %.2f)" % (
                matched_resource.replace("_", " "), 100 * tol, ratio)
    status, label = "inferred", "%s (inferred)" % supported
    if requested is not None:
        ok = True
        why = reason
        if requested == "A":
            ok = min_samples == 1
            why = reason if ok else "Category A needs one sample per item, but the baseline has at least %g" % min_samples
        elif requested == "B":
            ok = min_samples >= 2
            why = ("the baseline aggregates at least %g independent samples per item; no resource is verified as matched" % min_samples) if ok else \
                "Category B needs at least two independent samples per item"
        elif requested == "C":
            ok = matched and min_samples >= 1
            why = reason if ok else "Category C was requested, but %s" % (
                ("%s were not recorded on every paired item of both arms" % matched_resource.replace("_", " ")) if ratio is None else
                ("%s differ beyond the %.0f%% tolerance (MAS/SAS ratio %.2f)" % (matched_resource.replace("_", " "), 100 * tol, ratio)))
        elif requested == "D":
            mas_tok, sas_tok = mas_res.get("total_tokens"), sas_res.get("total_tokens")
            ok = min_samples >= 2 and mas_tok is not None and sas_tok is not None and sas_tok >= mas_tok
            why = ("the per-sample token pool spans the measured MAS cost (SAS pool %.0f tokens per item, MAS %.0f); the reported point is the vote over the "
                   "pool used, see `pace frontier` for the full isotonic frontier" % (sas_tok, mas_tok)) if ok else \
                "Category D needs at least two samples per item with token counts on both arms and a pool that reaches the measured MAS cost"
        status = "verified" if ok else "rejected"
        supported = requested if ok else supported
        reason = why
        label = ("%s (verified)" % requested) if ok else ("%s not verified (supports %s)" % (requested, supported))
    return {"requested": requested, "supported": supported, "status": status, "reason": reason, "label": label, "checks": checks}


def compare(
    mas: Any = None,
    sas: Any = None,
    gold: Any = None,
    k: int | None = None,
    *,
    mas_answers: Mapping[Any, Any] | None = None,
    sas_samples: Any = None,
    n_boot: int = 2000,
    seed: int = 0,
    baseline_category: str | None = None,
    matched_resource: str = "tokens",
    tol: float = 0.10,
    margin: float = 0.05,
    min_items: int = 20,
    on_unmatched: str = "flag",
    sas_reducer: str = "auto",
    strict_category: bool = True,
    score: str | None = None,
    reasoning_in_completion: bool | str = "auto",
) -> Any:
    """Paired comparison of a multi-agent system with a single-agent baseline.

    Two call forms:

    * ``compare(mas_answers, sas_samples, gold, k)`` (the original form): ``mas_answers`` maps item_id to the MAS answer, ``sas_samples`` is a
      DataFrame with item_id and answer columns, ``gold`` maps item_id to the gold answer. Returns the original dict {gap, ci, n, k}.
    * ``compare(mas, sas, ...)``: two logs (paths, DataFrames, lists of dicts or :class:`AuditResult`) aligned on ``item_id``. MAS rows are calls
      or final answers with a score; SAS rows are samples with an ``answer`` (and ``gold``, or pass ``gold=`` as a mapping) or a score. Returns a
      :class:`ComparisonResult`.

    Args (two-log form):
        k: number of SAS samples per item and trial to aggregate (default: all distinct samples).
        baseline_category: ``"A"``, ``"B"``, ``"C"`` or ``"D"`` to check the design you intend to report; ``None`` infers it. A requested
            category that the logs do not support raises ``ValueError`` unless ``strict_category=False``, in which case it is reported as not
            verified and the comparison is scoped as an accounting audit.
        matched_resource: the resource Category C is checked on: ``"tokens"`` (default), ``"reasoning_tokens"``, ``"calls"`` or ``"cost_usd"``.
        tol, margin, min_items: parity tolerance, smallest advantage of interest and minimum paired items of the directional rule.
        on_unmatched: ``"flag"`` (default) analyses the shared items and lists the unmatched ones; ``"raise"`` rejects any unmatched item_id.
        sas_reducer: ``"vote"`` (plurality over extracted answers), ``"mean"`` (mean sample score), or ``"auto"``.
    """
    if mas_answers is not None or sas_samples is not None or (isinstance(mas, Mapping) and gold is not None and k is not None):
        return _compare_answers(mas_answers if mas_answers is not None else mas, sas_samples if sas_samples is not None else sas, gold, k,
                                n_boot=n_boot, seed=seed)
    if mas is None or sas is None:
        raise TypeError("compare needs a MAS log and a SAS log")
    if baseline_category is not None:
        baseline_category = str(baseline_category).strip().upper()
        if baseline_category not in CATEGORIES:
            raise ValueError("baseline_category must be one of A, B, C, D (got %r)" % baseline_category)
    if matched_resource not in MATCHED_RESOURCES:
        raise ValueError("matched_resource must be one of %s" % ", ".join(MATCHED_RESOURCES))
    if on_unmatched not in ("flag", "raise"):
        raise ValueError("on_unmatched must be 'flag' or 'raise'")
    if sas_reducer not in ("auto", "vote", "mean"):
        raise ValueError("sas_reducer must be 'auto', 'vote' or 'mean'")
    if k is not None and int(k) < 1:
        raise ValueError("k must be >= 1")
    if gold is not None and not isinstance(gold, Mapping):
        raise TypeError("gold must be a mapping from item_id to the gold answer")

    mas_a = mas if isinstance(mas, AuditResult) else audit(mas, score=score, reasoning_in_completion=reasoning_in_completion)
    sas_a = sas if isinstance(sas, AuditResult) else audit(sas, score=score, reasoning_in_completion=reasoning_in_completion)
    issues: list[str] = []
    if mas_a.duplicates_dropped:
        issues.append("%d exact duplicate MAS rows were dropped" % mas_a.duplicates_dropped)
    if sas_a.duplicates_dropped:
        issues.append("%d exact duplicate SAS rows were dropped" % sas_a.duplicates_dropped)
    sas_items, sas_aggregation = _sas_items(sas_a, int(k) if k is not None else None, sas_reducer, gold, issues)
    mas_items = {i: v for i, v in mas_a.items.items() if v.get("score") is not None}
    unscored = len(mas_a.items) - len(mas_items)
    if unscored:
        issues.append("%d MAS items have no score and were left out" % unscored)

    only_mas = sorted(set(mas_items) - set(sas_items))
    only_sas = sorted(set(sas_items) - set(mas_items))
    if (only_mas or only_sas) and on_unmatched == "raise":
        raise ValueError("unmatched item_ids: %d only in MAS (%s), %d only in SAS (%s)" % (
            len(only_mas), ", ".join(only_mas[:5]), len(only_sas), ", ".join(only_sas[:5])))
    if only_mas or only_sas:
        issues.append("%d items only in the MAS log and %d only in the SAS log were left out of the paired analysis" % (len(only_mas), len(only_sas)))
    shared = sorted(set(mas_items) & set(sas_items))

    mas_res, sas_res = _arm_resources(mas_items, shared), _arm_resources(sas_items, shared)
    mas_res["aggregation"] = "final-round score"
    mas_res["aggregation_detail"] = "the mean score of the final-round rows of each trial, averaged over trials"
    sas_res["aggregation"] = "plurality vote" if sas_aggregation == "vote" else "mean sample score"
    sas_res["aggregation_detail"] = ("plurality vote over extracted answers (a tie between top answers gives the fraction of tied answers that are correct)"
                                     if sas_aggregation == "vote" else "the mean score of its samples (the expected accuracy of one sample)")
    if shared:
        sizes = sorted({sas_items[i]["samples"] for i in shared})
        sas_res["samples_per_item_label"] = ("%g samples per item" % sizes[0]) if len(sizes) == 1 else ("%g to %g samples per item" % (sizes[0], sizes[-1]))
        sas_res["samples_short"] = ("%g" % sizes[0]) if len(sizes) == 1 else ("%g to %g" % (sizes[0], sizes[-1]))
    ratios = {axis: (mas_res[axis] / sas_res[axis]) if (mas_res[axis] is not None and sas_res[axis] not in (None, 0)) else None
              for axis in ("total_tokens",) + RESOURCE_FIELDS}

    category = _check_category(baseline_category, mas_res, sas_res, sas_items, shared, matched_resource, tol)
    if category["status"] == "rejected" and strict_category:
        raise ValueError("baseline_category %s is not supported by these logs: %s. Pass strict_category=False to report it as not verified."
                         % (baseline_category, category["reason"]))
    scope = "resource-matched comparison" if category["supported"] in ("C", "D") and category["status"] != "rejected" else "retrospective accounting audit"

    diffs = [mas_items[i]["score"] - sas_items[i]["score"] for i in shared]
    if diffs:
        delta = sum(diffs) / len(diffs)
        lo, hi = _bootstrap(diffs, n_boot, seed) if len(diffs) >= 2 else (float("nan"), float("nan"))
        acc_m = sum(mas_items[i]["score"] for i in shared) / len(shared)
        acc_s = sum(sas_items[i]["score"] for i in shared) / len(shared)
    else:
        delta = lo = hi = acc_m = acc_s = None
    verdict = dict(_compare_module.verdict(delta, lo, hi, ratios["total_tokens"], len(shared), tol, margin, min_items))
    verdict["reason"] = verdict["reason"].replace("the candidate", "the MAS").replace("both traces", "both logs")
    clean = lambda x: None if (x is None or (isinstance(x, float) and math.isnan(x))) else x  # noqa: E731
    per_item = [{"item_id": i, "mas_score": mas_items[i]["score"], "sas_score": sas_items[i]["score"], "difference": mas_items[i]["score"] - sas_items[i]["score"],
                 "mas_trials": mas_items[i]["n_trials"], "sas_samples": sas_items[i]["samples"], "mas_tokens": mas_items[i]["total_tokens"],
                 "sas_tokens": sas_items[i]["total_tokens"]} for i in shared]
    return ComparisonResult(
        shared_items=len(shared), accuracy_mas=acc_m, accuracy_sas=acc_s, delta=clean(delta), ci=(clean(lo), clean(hi)),
        ci_method="paired bootstrap over items, %d resamples, seed %d" % (n_boot, seed), resources={"mas": mas_res, "sas": sas_res}, ratios=ratios,
        verdict=verdict, category=category, scope=scope, issues=issues,
        parameters={"k": k, "tol": tol, "margin": margin, "min_items": min_items, "matched_resource": matched_resource, "unmatched_mas": len(only_mas),
                    "unmatched_sas": len(only_sas), "unmatched_mas_ids": only_mas, "unmatched_sas_ids": only_sas, "n_boot": n_boot, "seed": seed},
        items=per_item,
    )


def _compare_answers(
    mas_answers: Mapping[Any, Any],
    sas_samples: Any,
    gold: Mapping[Any, Any],
    k: int,
    *,
    n_boot: int = 2000,
    seed: int = 0,
) -> dict[str, Any]:
    """Paired bootstrap of MAS accuracy minus k-sample plurality-vote accuracy (the original pace.compare)."""
    if k < 1:
        raise ValueError("k must be >= 1")
    rng = random.Random(seed)
    votes: dict[Any, Any] = {}
    for item_id, group in sas_samples.groupby("item_id"):
        answers = list(group["answer"].head(k))
        if answers:
            votes[item_id] = Counter(answers).most_common(1)[0][0]

    ids = sorted(set(mas_answers) & set(votes) & set(gold))
    if not ids:
        raise ValueError("No overlapping item_ids across mas_answers, sas_samples, and gold")

    diffs = [int(mas_answers[i] == gold[i]) - int(votes[i] == gold[i]) for i in ids]
    n = len(diffs)
    boots = sorted(sum(rng.choice(diffs) for _ in range(n)) / n for _ in range(n_boot))
    lo = boots[int(0.025 * n_boot)]
    hi = boots[int(0.975 * n_boot)]
    return {"gap": sum(diffs) / n, "ci": (lo, hi), "n": n, "k": k}
