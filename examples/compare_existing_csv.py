"""Offline example: size a token-equated baseline and compare multi-agent vs. sampled outputs."""

import pace


def main() -> None:
    plan = pace.plan_baseline(agents=4, rounds=3, prompt_tokens=400, msg_tokens=100)
    print(
        f"k_tok={plan.k_tok:.2f} | credit pool (>={plan.pool_credit}) | "
        f"refute pool (<={plan.pool_refute}) | est_tokens={plan.mas_tokens:.0f}"
    )


if __name__ == "__main__":
    main()
