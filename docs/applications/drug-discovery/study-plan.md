# Proposed evaluation plan: Drug discovery and pharmaceutical research

Status: proposed design, not a completed experiment.

## Question
Does agent collaboration improve the reliability of evidence curation and nonexperimental drug-research programming?

## Design
Use public, curated benchmark questions on published nonhazardous results and reproducible analysis of public data. Score answers against withheld annotations, with independent expert review.

## Candidate policies
1. One assistant answers with a frozen reference corpus.
2. Independent evidence summaries use the same verification rule.
3. One assistant revises under the same query and token budgets.
4. Retrieval, analysis and review agents share evidence.

## Outcomes
- Evidence precision
- Reproducible analysis rate
- Unsupported claims
- Query count, compute and curator time

## Controls
- Same evidence corpus and dataset splits
- Same reference identifiers
- No exposure to held-out labels

## Industry measure
Pharma informatics: correct evidence summaries per review-hour.

## Analysis unit
Question ID, reference claim, analysis artifact

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
Research-only evaluation; no compound design optimization, synthesis instructions, treatment advice or clinical claims.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- DrugAgent: Automating AI-aided Drug Discovery Programming through LLM Multi-Agent Collaboration: https://arxiv.org/abs/2411.15692
- FrontierDrugBench: https://arxiv.org/abs/2612.06918
