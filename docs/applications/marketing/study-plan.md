# Proposed evaluation plan: Marketing and consumer research

Status: proposed design, not a completed experiment.

## Question
Does a multi-agent analysis team summarize consumer research more accurately than independent analyses under similar budgets?

## Design
Use public or consented anonymized survey results and known aggregate statistics. Evaluate summaries against held-out factual references, not persuasive effectiveness.

## Candidate policies
1. One analyst summarizes the survey.
2. Independent summaries use the same factuality rubric.
3. One analyst revises using the same retrieval and calculation allowance.
4. Research, statistics and fact-checking agents share analyses.

## Outcomes
- Factual accuracy
- Segment-summary error
- Unsupported extrapolation
- Analyst time and compute cost

## Controls
- Same survey sample and weights
- Same data access
- Same prespecified segment definitions

## Industry measure
Market research: accurate evidence summaries per analyst-hour.

## Analysis unit
Survey question, segment, aggregate statistic

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
Synthetic consumers do not establish actual purchasing behavior; no deceptive targeting.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- LLM-Based Multi-Agent System for Simulating and Analyzing Marketing and Consumer Behavior: https://arxiv.org/abs/2510.18155
