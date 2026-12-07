"""PACE accounting of the public MAST AG2 traces (Cemri et al., "Why Do Multi-Agent LLM Systems Fail?", arXiv:2503.13657).

Reads the 38 annotated AG2 MathChat traces in traces/AG2 of the MAST repository at a pinned commit and reports only what the traces show:
the number of model-written messages, the characters they contain, the characters of transcript that precede each of them, the fixed
"Continue" replies of the proxy agent, the correctness flag, and the 22 MAST failure-mode labels. The traces record no token usage, cost or
latency, so those axes stay missing (they are not estimated from characters), no single-agent baseline exists, and no PACE verdict is possible.

    python examples/mast_case_study.py --out mast-output                     # downloads the 38 files (about 0.3 MB) once, then works offline
    python examples/mast_case_study.py --source-dir path/to/MAST --out mast-output   # a local checkout of the pinned commit

Each downloaded file is checked against the git blob hash recorded in the repository tree at the pinned commit.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean, median
from urllib.request import Request, urlopen

REPO = "multi-agent-systems-failure-taxonomy/MAST"
REVISION = "a70542e541b2104ef8fcd785778179e173fb8d70"
RAW = "https://raw.githubusercontent.com/%s/%s/" % (REPO, REVISION)
TREE = "https://api.github.com/repos/%s/git/trees/%s?recursive=1" % (REPO, REVISION)
USER_AGENT = "pace-eval-case-study"
PREFIX = "traces/AG2/"
CONTINUE = "Continue. Please keep solving the problem until you need to query."


# ====================================================================================================
# Pinned, verified access to the MAST repository
# ====================================================================================================

def _get(url: str) -> bytes:
    with urlopen(Request(url, headers={"User-Agent": USER_AGENT}), timeout=120) as response:
        return response.read()


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


class MastSource:
    """Files of the MAST repository at REVISION, from a local checkout or downloaded once into a cache and verified by git blob hash."""

    def __init__(self, source_dir: Path | None, cache_dir: Path) -> None:
        self.source_dir, self.cache_dir = source_dir, cache_dir
        self._tree: dict[str, str] | None = None

    def tree(self) -> dict[str, str]:
        """Path to blob hash for every file in the repository at REVISION."""
        if self._tree is None:
            cached = self.cache_dir / "tree.json"
            if cached.exists():
                data = json.loads(cached.read_text(encoding="utf-8"))
            elif self.source_dir is not None:
                data = {"tree": [{"path": p.relative_to(self.source_dir).as_posix(), "type": "blob", "sha": None}
                                 for p in self.source_dir.rglob("*") if p.is_file() and ".git" not in p.parts]}
            else:
                data = json.loads(_get(TREE))
                if data.get("truncated"):
                    raise RuntimeError("the repository tree listing was truncated; use --source-dir with a local checkout")
                cached.parent.mkdir(parents=True, exist_ok=True)
                cached.write_text(json.dumps(data), encoding="utf-8")
            self._tree = {e["path"]: e.get("sha") for e in data["tree"] if e.get("type") == "blob"}
        return self._tree

    def files(self, prefix: str, suffix: str = ".json") -> list[str]:
        return sorted(p for p in self.tree() if p.startswith(prefix) and p.endswith(suffix))

    def read(self, path: str) -> bytes:
        if self.source_dir is not None:
            data = (self.source_dir / path).read_bytes()
        else:
            target = self.cache_dir / path
            if target.exists():
                data = target.read_bytes()
            else:
                data = _get(RAW + path)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
        expected = self.tree().get(path)
        if expected and git_blob_sha(data) != expected:
            raise ValueError("%s does not match the blob hash at %s (expected %s)" % (path, REVISION[:7], expected))
        return data

    def read_many(self, paths: list[str], workers: int = 8) -> dict[str, bytes]:
        with ThreadPoolExecutor(workers) as pool:
            return dict(zip(paths, pool.map(self.read, paths)))


# ====================================================================================================
# Observable quantities of one AG2 trace
# ====================================================================================================

def text_of(message: dict) -> str:
    content = message.get("content")
    return "".join(content) if isinstance(content, list) else str(content or "")


def other_data(record: dict) -> dict:
    value = record.get("other_data", {})
    if isinstance(value, str):  # some MAST files store this field as the repr of a Python dict
        value = ast.literal_eval(value)
    return value if isinstance(value, dict) else {}


def is_model_written(index: int, message: dict) -> bool:
    """True for a message an LLM agent wrote. Not model-written: the opening task message, the MathChat proxy (it runs code and sends fixed
    replies), code-execution output, and AG2's fixed group-chat introduction."""
    text = text_of(message)
    if index == 0 or message.get("name") == "mathproxyagent":
        return False
    if text.startswith("exitcode:") or text.startswith("Hello everyone. We have assembled a great team today"):
        return False
    return True


def trace_quantities(record: dict) -> dict:
    messages = [m for m in record.get("trajectory", []) if isinstance(m, dict)]
    lengths = [len(text_of(m)) for m in messages]
    written = [i for i, m in enumerate(messages) if is_model_written(i, m)]
    info = other_data(record)
    correct = info.get("correct")
    if isinstance(correct, str):
        correct = correct.strip().lower() == "true"
    return {
        "item_id": record.get("instance_id"),
        "correct": correct,
        "messages": len(messages),
        "model_messages": len(written),
        "model_chars": sum(lengths[i] for i in written),
        "prior_transcript_chars": sum(sum(lengths[:i]) for i in written),
        "continue_replies": sum(1 for m in messages if text_of(m).startswith(CONTINUE)),
        "authors": sorted({str(messages[i].get("name")) for i in written}),
        "perturbation_type": info.get("perturbation_type"),
    }


def failure_labels(record: dict) -> dict[str, bool]:
    options = (record.get("note") or {}).get("options") or {}
    return {name: str(value).strip().lower() == "yes" for name, value in options.items()}


def pace_rows(record: dict, q: dict) -> list[dict]:
    """One PACE row per model-written message: a call with unknown token usage (null, not zero); the item's correctness on a final-answer row."""
    rows = [{"item_id": q["item_id"], "agent": "assistant", "round": k + 1, "prompt_tokens": None, "completion_tokens": None}
            for k in range(q["model_messages"])]
    rows.append({"item_id": q["item_id"], "correct": q["correct"]})
    return rows


def _stats(values: list[float]) -> dict:
    return {"n": len(values), "mean": round(mean(values), 2) if values else None, "median": median(values) if values else None}


def analyse(records: dict[str, dict]) -> dict:
    import pace

    quantities = {path: trace_quantities(rec) for path, rec in records.items()}
    human = {p: q for p, q in quantities.items() if p.endswith("_human.json")}
    audit = pace.audit([row for p, rec in records.items() for row in pace_rows(rec, quantities[p])])

    by_outcome = {}
    for label, flag in (("correct", True), ("incorrect", False)):
        group = [q for q in quantities.values() if q["correct"] is flag]
        by_outcome[label] = {k: _stats([q[k] for q in group]) for k in ("model_messages", "model_chars", "prior_transcript_chars", "continue_replies")}

    modes = {}
    labels = {p: failure_labels(records[p]) for p in human}
    names = sorted({n for d in labels.values() for n in d})
    for name in names:
        yes = [human[p] for p in human if labels[p].get(name)]
        no = [human[p] for p in human if not labels[p].get(name)]
        modes[name] = {"traces_with_label": len(yes),
                       "model_messages": {"with": _stats([q["model_messages"] for q in yes]), "without": _stats([q["model_messages"] for q in no])},
                       "prior_transcript_chars": {"with": _stats([q["prior_transcript_chars"] for q in yes]),
                                                  "without": _stats([q["prior_transcript_chars"] for q in no])}}
    all_q = list(quantities.values())
    return {
        "source": {"repository": "https://github.com/" + REPO, "revision": REVISION, "path": PREFIX, "files": len(records),
                   "files_with_human_suffix": len(human)},
        "observed_axes": ["model-written messages per trace", "characters of model-written text", "characters of transcript before each model-written message",
                          "fixed proxy replies", "correctness flag", "MAST failure-mode labels"],
        "not_recorded": ["prompt and completion tokens", "reasoning tokens", "cost", "latency", "a single-agent baseline on the same items"],
        "pace_audit_summary": audit.summary(),
        "accuracy": {"correct": sum(1 for q in all_q if q["correct"] is True), "incorrect": sum(1 for q in all_q if q["correct"] is False)},
        "overall": {k: _stats([q[k] for q in all_q]) for k in ("model_messages", "model_chars", "prior_transcript_chars", "continue_replies")},
        "share_of_traces_with_continue_replies": round(sum(1 for q in all_q if q["continue_replies"]) / len(all_q), 3),
        "by_outcome": by_outcome,
        "failure_modes_human_labelled": modes,
        "per_trace": [dict(q, file=p.rsplit("/", 1)[-1]) for p, q in sorted(quantities.items())],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=Path("mast-output"))
    parser.add_argument("--source-dir", type=Path, help="local checkout of the MAST repository at the pinned revision")
    parser.add_argument("--cache", type=Path, help="download cache (default: <out>/mast-cache)")
    args = parser.parse_args(argv)
    try:
        import pace  # noqa: F401
    except ImportError:  # source checkout without installation
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    source = MastSource(args.source_dir, args.cache or args.out / "mast-cache")
    paths = [p for p in source.files(PREFIX) if p.count("/") == 2]  # traces/AG2/<file>.json, not the experiments subfolder
    records = {p: json.loads(b.decode("utf-8")) for p, b in source.read_many(paths).items()}
    report = analyse(records)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "mast_ag2_summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(report["pace_audit_summary"])
    print(json.dumps({k: report[k] for k in ("source", "accuracy", "overall", "share_of_traces_with_continue_replies", "by_outcome")}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
