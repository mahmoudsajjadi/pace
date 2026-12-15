# PACE evidence reference

Primary source: [arXiv:2611.17610v2](https://arxiv.org/html/2611.17610v2). This is a preprint. The public-log case studies are separate analyses.

## P01 — Methodology
PACE is a resource-aware evaluation protocol for multi-agent LLM comparisons. It separates independent sampling, resource use and coordination through four comparator categories and six resource axes.

**Scope:** It is not a universal benchmark or evidence that any architecture is always better.
**Source:** [Section 3](https://arxiv.org/html/2611.17610v2)

## P02 — Directional feasibility
For a positive target gain, use a reference with at least as much of the declared resource; to show the target does not clear a reference, the matching or better reference must use no more.

**Scope:** Assess the relevant declared axes, tolerance, comparable task and information conditions. This is not by itself causal identification.
**Source:** [Section 3; definitions](https://mahmoudsajjadi.github.io/pace/metrics/)

## P03 — Evidence corpus
The v2 audit covers 9 studies, 516 configurations and 834 contrasts.

**Scope:** Structured, nonsystematic corpus; correlated contrasts and unequal study representation limit generalization.
**Source:** [Section 4](https://arxiv.org/html/2611.17610v2)

## P04 — Changing the comparator
53 of 123 paired contrasts positive against greedy become nonpositive against a sampled baseline. Across 72 deduplicated cells the study-equally-weighted sampling gap is −0.036.

**Scope:** The 53/123 statistic is not the same denominator as the Category B/C result; sampling does not establish token matching.
**Source:** [Section 4](https://arxiv.org/html/2611.17610v2)

## P05 — Sampled or budget-matched comparisons
352 of 474 Category B/C contrasts are nonpositive; the mean difference is −0.042.

**Scope:** Not all contrasts use equal measured total tokens. These are descriptive corpus results, not universal probabilities.
**Source:** [Section 4](https://arxiv.org/html/2611.17610v2)

## P06 — Controlled shared-evidence experiment
In the controlled Llama 3.1 8B MMLU-Pro experiment, debate and mixture-of-agents trail the equal-token self-consistency frontier (−0.015 and −0.072).

**Scope:** Specific model, task and experimental settings; no claim about all frontier models.
**Source:** [Section 5](https://arxiv.org/html/2611.17610v2)

## P07 — Distributed-information control
Hidden Profile split-view debate scores 0.182, versus lower-budget voting 0.109, content-mismatched placebo 0.248 and chance 0.250.

**Scope:** This does not establish a successful semantic coordination gain or equal-token advantage.
**Source:** [Section 5](https://arxiv.org/html/2611.17610v2)

## P08 — Fewer calls can cost more tokens
A public-log audit compares 6-call debate with 8-sample self-consistency on 400 paired GSM8K items and finds approximately 1.516 times the total tokens for debate.

**Scope:** Single model-task-seed stratum, descriptive only; not a result of the original v2 paper or an upstream endorsement.
**Source:** [Public GSM8K audit](https://mahmoudsajjadi.github.io/pace/blog/soc-case-study.html)

## P09 — Positive trade-offs
In two public Llama 3.1 70B MMLU-Pro run summaries, debate accuracy is 0.693 versus 0.669 for self-consistency, with higher total tokens and lower estimated GPU time.

**Scope:** Different resource budgets; no matched-budget or causal claim; GPU time is estimated.
**Source:** [Public MMLU-Pro audit](https://mahmoudsajjadi.github.io/pace/blog/wunderlich-case-study.html)

## P10 — Software and reporting
The official pace-eval package and Evaluation Card support planning and auditing comparisons.

**Scope:** Report the installed version; do not claim native integration or actual execution without checking.
**Source:** [Official software and citation guide](https://mahmoudsajjadi.github.io/pace/cite/)
