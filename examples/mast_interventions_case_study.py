"""PACE accounting of the MAST AG2 intervention runs: does an accuracy gain come with more model-written messages and more text?

Reads traces/AG2/experiments of the MAST repository (Cemri et al., arXiv:2503.13657) at a pinned commit: GPT-4o (default) or GPT-4 runs of
AG2 MathChat in three configurations, each over six seeds (42 to 47) on the same problems:

    baseline      orig_prompt_orig_topology  (two-agent MathChat: an LLM assistant and a proxy that runs code)
    prompt        impr_prompt_orig_topology  (the improved prompt, same two-agent topology)
    topology      impr_prompt_impr_topology  (the improved prompt and a group chat of problem solver, code executor and verifier)

For every configuration it reports per-item accuracy (seeds averaged within an item, so an item counts once), the model-written messages, the
characters of model-written text, and the characters of transcript preceding each model-written message, then pairs each intervention with
the baseline on the items present in all three configurations (paired bootstrap over items). The traces record no tokens, cost or latency,
so token parity cannot be assessed and no single-agent arm exists: the analysis can say what an intervention cost in visible messages and
text, not whether its gain reflects coordination rather than additional computation.

    python examples/mast_interventions_case_study.py --out mast-output                # downloads about 3,600 files (33 MB) once
    python examples/mast_interventions_case_study.py --model gpt-4 --out mast-output
    python examples/mast_interventions_case_study.py --source-dir path/to/MAST --out mast-output
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from mast_case_study import REVISION, MastSource, trace_quantities  # noqa: E402

CONFIGS = {"baseline": "orig_prompt_orig_topology", "prompt": "impr_prompt_orig_topology", "topology": "impr_prompt_impr_topology"}
SEEDS = (42, 43, 44, 45, 46, 47)
AXES = ("model_messages", "model_chars", "prior_transcript_chars", "continue_replies")


def experiment_paths(source: MastSource, model: str) -> dict[tuple[str, int], list[str]]:
    paths = {}
    for arm, config in CONFIGS.items():
        for seed in SEEDS:
            prefix = "traces/AG2/experiments/trajs_%s_%s_%d/" % (model, config, seed)
            paths[(arm, seed)] = source.files(prefix)
    return paths


def bootstrap(diffs: list[float], n_boot: int = 4000, seed: int = 0) -> tuple[float, float]:
    rng = random.Random(seed)
    n = len(diffs)
    boots = sorted(sum(rng.choice(diffs) for _ in range(n)) / n for _ in range(n_boot))
    return boots[int(0.025 * n_boot)], boots[int(0.975 * n_boot)]


def analyse(runs: dict[tuple[str, int], list[dict]], model: str) -> dict:
    import pace

    audits, seed_accuracy, authors = {}, defaultdict(dict), defaultdict(lambda: defaultdict(int))
    for arm in CONFIGS:
        rows = []
        for seed in SEEDS:
            qs = runs[(arm, seed)]
            scored = [q for q in qs if q["correct"] is not None]
            seed_accuracy[arm][seed] = {"items": len(qs), "accuracy": round(sum(q["correct"] for q in scored) / len(scored), 4) if scored else None}
            for q in qs:
                for name in q["authors"]:
                    authors[arm][name] += 1
                # one call row per model-written message (token usage unknown: null), plus a final-answer row with the correctness flag
                rows += [{"item_id": q["item_id"], "trial_id": seed, "round": k + 1, "prompt_tokens": None, "completion_tokens": None,
                          "chars": None} for k in range(q["model_messages"])]
                rows.append({"item_id": q["item_id"], "trial_id": seed, "correct": q["correct"]})
        audits[arm] = (pace.audit(rows), {(q["item_id"], seed): q for seed in SEEDS for q in runs[(arm, seed)]})

    shared = sorted(set.intersection(*(set(i for i, v in a.items.items() if v["score"] is not None) for a, _ in audits.values())))

    def item_mean(arm: str, item: str, axis: str) -> float:
        per_seed = [q[axis] for (i, _), q in audits[arm][1].items() if i == item]
        return sum(per_seed) / len(per_seed)

    means = {arm: {axis: sum(item_mean(arm, i, axis) for i in shared) / len(shared) for axis in AXES} for arm in CONFIGS}
    arms = {}
    for arm in CONFIGS:
        audit = audits[arm][0]
        arms[arm] = {
            "config": CONFIGS[arm],
            "items_scored": sum(1 for v in audit.items.values() if v["score"] is not None),
            "accuracy_on_shared_items": round(sum(audit.items[i]["score"] for i in shared) / len(shared), 4),
            "accuracy_by_seed": seed_accuracy[arm],
            "per_item_means_on_shared_items": {axis: round(value, 3) for axis, value in means[arm].items()},
            "message_authors": dict(sorted(authors[arm].items())),
            "pace_audit_summary": audit.summary(),
        }
    contrasts = {}
    # topology_vs_prompt isolates the topology change: both arms use the improved prompt.
    for arm, ref in (("prompt", "baseline"), ("topology", "baseline"), ("topology", "prompt")):
        diffs = [audits[arm][0].items[i]["score"] - audits[ref][0].items[i]["score"] for i in shared]
        lo, hi = bootstrap(diffs)
        ratios = {axis: (round(means[arm][axis] / means[ref][axis], 3) if means[ref][axis] else None) for axis in AXES}
        contrasts["%s_vs_%s" % (arm, ref)] = {
            "accuracy_gain": round(sum(diffs) / len(diffs), 4), "ci95": [round(lo, 4), round(hi, 4)],
            "interval": "paired bootstrap over %d shared items, 4000 resamples, seed 0; seeds averaged within item" % len(shared),
            "resource_ratios": ratios,
            "items_better": sum(1 for d in diffs if d > 0), "items_worse": sum(1 for d in diffs if d < 0), "items_equal": sum(1 for d in diffs if d == 0),
        }
    return {
        "source": {"repository": "https://github.com/multi-agent-systems-failure-taxonomy/MAST", "revision": REVISION, "model": model,
                   "seeds": list(SEEDS), "configs": CONFIGS},
        "shared_items": len(shared),
        "arms": arms,
        "contrasts": contrasts,
        "not_recorded": ["prompt and completion tokens", "cost", "latency", "group-chat speaker-selection calls (not written to the transcript)",
                         "a single-agent baseline on the same items"],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=Path("mast-output"))
    parser.add_argument("--model", choices=("gpt-4o", "gpt-4"), default="gpt-4o")
    parser.add_argument("--source-dir", type=Path, help="local checkout of the MAST repository at the pinned revision")
    parser.add_argument("--cache", type=Path, help="download cache (default: <out>/mast-cache)")
    args = parser.parse_args(argv)
    try:
        import pace  # noqa: F401
    except ImportError:
        sys.path.insert(0, str(HERE.parent))
    source = MastSource(args.source_dir, args.cache or args.out / "mast-cache")
    paths = experiment_paths(source, args.model)
    flat = [p for ps in paths.values() for p in ps]
    data = source.read_many(flat)
    runs = {key: [trace_quantities(json.loads(data[p].decode("utf-8"))) for p in ps] for key, ps in paths.items()}
    report = analyse(runs, args.model)
    args.out.mkdir(parents=True, exist_ok=True)
    out = args.out / ("mast_ag2_interventions_%s.json" % args.model)
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("source", "shared_items", "contrasts")}, indent=1))
    for arm, info in report["arms"].items():
        print(arm, info["accuracy_on_shared_items"], info["per_item_means_on_shared_items"], info["message_authors"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
