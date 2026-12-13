# Draft resource-aware inference evaluation reporting addendum

Status: independent proposal for consultation; not an official requirement of any venue. PACE is one candidate implementation, not a required dependency. Authors may use equivalent methods; cite only the specific work used or discussed. Scope: empirical submissions claiming comparative gains in inference-time AI systems where architecture or resource choices may confound the conclusion. Theory-only work and unrelated experiments are outside scope. A descriptive cost/performance claim need not establish causal coordination benefits.

## Proposed submission questions

1. Does a central claim compare systems whose inference-time resources may differ? Yes / No / Unclear; explain.
2. Are target and reference policies, model versions, task definitions and scoring rules documented? Yes / Partial / No / N/A; location.
3. Are relevant resource axes measured or explicitly marked estimated, unavailable or not applicable? Yes / Partial / No / N/A; location.
4. Is the reference family sufficiently strong and relevant to the claim, including independent sampling or additional reasoning where appropriate? Yes / Partial / No / N/A; rationale.
5. Is the comparison budget specified, including unit, aggregation, tolerance, ceiling and failures? Yes / Partial / No / N/A; location.
6. Are paired items, repeat counts, uncertainty method, policy-selection procedure and support limits disclosed? Yes / Partial / No / N/A; location.
7. Does the conclusion stay within the evidence (pairwise difference versus measured frontier versus causal attribution)? Yes / Partial / No / N/A; explain.

Unmeasured proprietary reasoning tokens and non-releasable raw traces are not automatic rejection grounds. Explain limitations and provide safe aggregate evidence. No arbitrary score threshold. No required PACE citation, dependency, badge or upload. If resources cannot be controlled, qualify the claims and explain the tradeoffs.

## Optional one-column table

| Field | Target | Reference | Evidence |
|---|---|---|---|
| Task and score | [fill] | [fill] | [location] |
| Model/version and policy | [fill] | [fill] | [location] |
| Total tokens/item | [fill or n/r] | [fill or n/r] | [method] |
| Reasoning tokens/item | [fill or n/r] | [fill or n/r] | [method] |
| Cost/item | [fill or n/r] | [fill or n/r] | [pricing snapshot] |
| Latency | [fill or n/r] | [fill or n/r] | [wall-clock vs summed] |
| Independent trajectories | [fill or n/r] | [fill or n/r] | [definition] |
| External resources | [fill or n/r] | [fill or n/r] | [tool accounting] |
| Calls | [fill] | [fill] | [separate from samples] |
| Observed score gap, interval | [fill] | reference | [estimator/version] |
| Budget/support | [fill] | [fill] | [feasibility] |

## Reviewer guidance

Assess whether claims are justified by the documented comparison, not whether a named package was used. Flag weak baselines only if relevant to a central claim. Request reasonable clarifications or qualify conclusions; do not demand unrelated new experiments, proprietary traces, citations to one's own work, or PACE use as a condition of acceptance. Apply venue anonymity and reviewer-AI policies. Keep submitted manuscripts confidential. Assess incomplete evidence in context; a checklist-complete report is not proof of scientific validity.

## Pilot design

Recruit multiple independent labs, both proponents and skeptics of multi-agent methods. Preregister a comparison of ordinary reproducibility reporting versus this addendum. Sample eligible published studies transparently and report inter-rater agreement, reviewer time, author completion time, missing-data rates, disagreement resolution, and whether claim scope changes. Use public or consented materials, not confidential submissions. Include theory/non-applicable examples and commercial API limitations. Report null and unfavorable findings. Use measured results to revise the questions. Seek an optional workshop pilot first, then a voluntary venue appendix, then a scoped reporting requirement if supported by the evidence.
