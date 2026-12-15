# Proposed evaluation plan: Scientific discovery and AI scientists

Status: proposed design, not a completed experiment.

## Question
Does an AI scientist team generate more useful, testable hypotheses than independent generation and matched iterative critique?

## Design
Define a bounded scientific question and a dated literature snapshot. Evaluate candidate hypotheses using prespecified criteria and blinded domain experts; keep any downstream experimental validation independent of model selection.

## Candidate policies
1. One model generates a ranked hypothesis list.
2. Independent candidate sets are combined with the same ranking rule.
3. One model iteratively critiques and revises proposals with the same evidence and budget.
4. A generator, critic and synthesis team exchanges messages and produces a ranked list.

## Outcomes
- Expert-rated plausibility, novelty and testability
- Reference-supported claims and duplicate hypotheses
- Independent computational or experimental validation where feasible
- Tokens, literature retrievals, simulation calls, laboratory resources and expert time

## Controls
- Fix the number of submitted candidates or report coverage separately.
- Give each arm the same search corpus and validation tool access.
- Define novelty relative to a dated corpus, not model confidence.
- Keep exploratory hypotheses distinct from verified discoveries; observe domain safety and ethics requirements.

## Industry measure
R&D: independently validated hypotheses per review or experiment budget.

## Analysis unit
Research question; hypothesis ID; novelty rating; validation status

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
Extra candidate generation can explain an apparent advantage. Report a matched candidate-selection comparator and distinguish expert judgment from demonstrated scientific discovery.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- Accelerating scientific discovery with Co-Scientist: https://www.nature.com/articles/s41586-026-10644-y
- PaperQA2: https://arxiv.org/abs/2409.13740
