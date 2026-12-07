"""High-level Python API for Parity-Aware Compute Evaluation (PACE).

Provides a minimal workflow for sizing token-equated single-agent baselines,
running independent sample pools, and computing paired bootstrap frontier gaps.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import math
import random
from typing import Any, Callable, Iterable


@dataclass(frozen=True)
class BaselinePlan:
    """Directional token-equated single-agent sample pool plan."""

    k_tok: float
    r: float
    pool_credit: int  # ceil(k_tok): >= MAS token budget (win credits coordination)
    pool_refute: int  # floor(k_tok): <= MAS token budget (tie/loss rules out gain)
    mas_tokens: float


def plan_baseline(
    agents: int,
    rounds: int,
    prompt_tokens: float,
    msg_tokens: float,
) -> BaselinePlan:
    """Compute token-equated pool size under previous-round all-to-all message passing.

    Formula: k_tok = K*T + (T - 1)*K*(K - 1)*r, where r = msg_tokens / (prompt_tokens + msg_tokens).
    """
    if agents < 1 or rounds < 1:
        raise ValueError("agents and rounds must be >= 1")
    if prompt_tokens <= 0 or msg_tokens < 0:
        raise ValueError("prompt_tokens must be > 0 and msg_tokens >= 0")

    k_val, t_val = int(agents), int(rounds)
    denom = float(prompt_tokens) + float(msg_tokens)
    r = float(msg_tokens) / denom
    k_tok = k_val * t_val + (t_val - 1) * k_val * (k_val - 1) * r
    return BaselinePlan(
        k_tok=k_tok,
        r=r,
        pool_credit=math.ceil(k_tok),
        pool_refute=math.floor(k_tok),
        mas_tokens=k_tok * denom,
    )


def plan_from_df(mas_df: Any) -> BaselinePlan:
    """Estimate k_tok directly from measured multi-agent call logs.

    Expected DataFrame columns: item_id, round, prompt_tokens, completion_tokens.
    """
    required = {"item_id", "round", "prompt_tokens", "completion_tokens"}
    missing = required - set(mas_df.columns)
    if missing:
        raise ValueError(f"mas_df is missing required columns: {sorted(missing)}")

    total_tok = mas_df["prompt_tokens"] + mas_df["completion_tokens"]
    per_item = total_tok.groupby(mas_df["item_id"]).sum()
    first_round = mas_df[mas_df["round"] == mas_df["round"].min()]
    per_sample = float((first_round["prompt_tokens"] + first_round["completion_tokens"]).mean())
    if per_sample <= 0:
        raise ValueError("Mean first-round tokens per sample must be > 0")
    mean_item_tokens = float(per_item.mean())
    k_tok = mean_item_tokens / per_sample
    return BaselinePlan(
        k_tok=k_tok,
        r=float("nan"),
        pool_credit=math.ceil(k_tok),
        pool_refute=math.floor(k_tok),
        mas_tokens=mean_item_tokens,
    )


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


def compare(
    mas_answers: dict[Any, Any],
    sas_samples: Any,
    gold: dict[Any, Any],
    k: int,
    *,
    n_boot: int = 2000,
    seed: int = 0,
) -> dict[str, Any]:
    """Paired bootstrap of MAS accuracy minus k-sample plurality-vote accuracy."""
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
