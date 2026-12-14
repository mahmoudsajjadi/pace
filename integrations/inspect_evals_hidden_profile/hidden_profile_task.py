"""Standalone Inspect AI @task evaluation for the PACE Hidden Profile Control benchmark.

Designed for inclusion in the UK AI Security Institute Inspect Evals Register
(https://github.com/UKGovernmentBEIS/inspect_evals/blob/main/EVAL_REGISTER.md).
"""

from __future__ import annotations

from inspect_ai import Task, task
from inspect_ai.dataset import Sample, hf_dataset
from inspect_ai.scorer import choice
from inspect_ai.solver import multiple_choice

# Pinned Hugging Face dataset commit/revision for reproducibility
DATASET_REPO = "sajjadi/hidden-profile-control"
DATASET_REVISION = "b1964d84177940488faca2ea0dec7a1ff921c2b5"
DATASET_SPLIT = "train"


def record_to_sample(record: dict) -> Sample:
    """Convert a Hidden Profile Control record into an Inspect AI Sample."""
    prompt_parts = [record.get("question", "")]
    if record.get("shared_context"):
        prompt_parts.insert(0, str(record["shared_context"]))
    if record.get("clues"):
        prompt_parts.append(str(record["clues"]))

    choices = record.get("choices") or [
        record.get("option_a", "A"),
        record.get("option_b", "B"),
        record.get("option_c", "C"),
        record.get("option_d", "D"),
    ]
    target = str(record.get("answer", record.get("target", "A"))).strip().upper()
    return Sample(
        id=str(record.get("id", "")),
        input="\n\n".join(p for p in prompt_parts if p),
        choices=[str(c) for c in choices],
        target=target,
        metadata={
            "benchmark": "pace_hidden_profile_control",
            "regime": record.get("regime", "partitioned_evidence"),
            "pace_paper": "https://arxiv.org/abs/2611.17610",
        },
    )


@task
def pace_hidden_profile_control(limit: int | None = None) -> Task:
    """Evaluate single-agent or multi-agent solvers on PACE Hidden Profile Control."""
    dataset = hf_dataset(
        path=DATASET_REPO,
        revision=DATASET_REVISION,
        split=DATASET_SPLIT,
        sample_fields=record_to_sample,
        limit=limit,
    )
    return Task(
        dataset=dataset,
        solver=[multiple_choice()],
        scorer=choice(),
        metadata={
            "name": "PACE Hidden Profile Control",
            "protocol": "Parity-Aware Compute Evaluation (PACE)",
            "paper": "https://arxiv.org/abs/2611.17610",
            "repository": "https://github.com/mahmoudsajjadi/pace",
        },
    )
