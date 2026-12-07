"""Run PACE on two public MMLU-Pro run summaries from Wunderlich et al."""

import argparse
import ast
import json
from pathlib import Path
import subprocess
import sys
from urllib.request import urlopen


REVISION = "ac7fca3c68b197185768da6ec591dd6f87229f03"
SOURCE = (
    "https://raw.githubusercontent.com/Multi-Agent-LLMs/lm-evaluation-harness/"
    f"{REVISION}/pipeline_evaluations/full_runs/leaderboard_mmlu_pro/"
)
RUNS = {
    "self-consistency": "leaderboard_mmlu_pro-self_consistency_cot_api-20241103_163150",
    "debate": "leaderboard_mmlu_pro-debate_api-20241111_163727",
}


def read_source(filename, source_dir):
    if source_dir is not None:
        return (source_dir / filename).read_text(encoding="utf-8")
    with urlopen(SOURCE + filename, timeout=60) as response:
        return response.read().decode("utf-8")


def convert_run(stem, source_dir):
    summary = json.loads(read_source(stem + ".json", source_dir))
    settings = summary["pipeline_args"]
    compute = summary["compute"]["total"]
    model = settings["pretrained"]
    prefix = f"Generated tokens for {model}: "
    log = read_source(stem + ".log", source_dir)
    token_line = next((line for line in reversed(log.splitlines()) if line.startswith(prefix)), None)
    if token_line is None:
        raise ValueError(f"Missing token counters for {stem}")
    counts = ast.literal_eval(token_line.removeprefix(prefix))
    if any(counts[key] != compute[key] for key in counts):
        raise ValueError(f"Token or API counters disagree for {stem}")

    # The card accepts one aggregate row. No per-call costs or scores are imputed.
    return {
        "item": stem,
        "agent": "pipeline",
        "round": 0,
        "correct": None,
        "granularity": "run",
        "source": SOURCE + stem + ".json",
        "task_count": summary["compute"]["n_tasks"],
        "reported_accuracy": summary["results"][settings["task"]]["acc,none"],
        "prompt_tokens": counts["prompt_tokens"],
        "completion_tokens": counts["completion_tokens"],
        "total_tokens": counts["total_tokens"],
        "estimated_gpu_prefill_s": compute["time_prefill"],
        "estimated_gpu_decode_s": compute["time_decode"],
        "estimated_gpu_total_s": compute["time"],
    }, settings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("wunderlich-output"))
    parser.add_argument("--source-dir", type=Path, help="Read the four source files locally")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    pace = [sys.executable, "-m", "pace"]

    runs = {}
    for arm, stem in RUNS.items():
        row, settings = convert_run(stem, args.source_dir)
        runs[arm] = row, settings
        trace = args.out / f"{arm}.jsonl"
        card = args.out / f"{arm}.card.json"
        trace.write_text(json.dumps(row) + "\n", encoding="utf-8")
        subprocess.run([*pace, "card", str(trace), "--json", "--output", str(card)], check=True)

    baseline, baseline_settings = runs["self-consistency"]
    _, debate_settings = runs["debate"]
    # Run-level tokens per configured sample proxy for prompt and message lengths.
    samples = baseline["task_count"] * baseline_settings["n_sequences"]
    pool = subprocess.check_output([
        *pace, "pool-size",
        "--agents", str(debate_settings["n_agents"]),
        "--rounds", str(debate_settings["n_debate_rounds"]),
        "--prompt-tokens", str(baseline["prompt_tokens"] / samples),
        "--msg-tokens", str(baseline["completion_tokens"] / samples),
        "--topology", "last_round_peers", "--json",
    ])
    (args.out / "pool-size.json").write_bytes(pool)


if __name__ == "__main__":
    main()
