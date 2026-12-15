# Proposed evaluation plan: Agriculture and precision farming

Status: proposed design, not a completed experiment.

## Question
Does a crop-information and review team improve the accuracy of agricultural advisory answers beyond equally resourced single-model retrieval?

## Design
Use dated public agronomy questions with region, crop and season metadata; have agronomists score evidence accuracy against authorized reference material.

## Candidate policies
1. One assistant answers agronomy questions.
2. Independent answers use a fixed expert-rubric selection procedure.
3. One assistant revises under equal retrieval budgets.
4. Crop, local-context and review agents share evidence.

## Outcomes
- Reference accuracy
- Region/season applicability
- Unsupported recommendations
- Query count and expert review time

## Controls
- Same climate and crop context
- Same regional source access
- Report results across locations

## Industry measure
Agricultural advisory platforms: accurate reviewed answers per service cost.

## Analysis unit
Question ID, crop, region, season

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
Use offline advisory evaluation only; do not deploy unvalidated farm treatment recommendations.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- AI AgriBench and CropWizard benchmarking research: https://publish.illinois.edu/cropwizard/benchmarking-research-and-ai-agribench/
