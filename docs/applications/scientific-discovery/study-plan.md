# Proposed evaluation plan: Scientific discovery and AI scientists

Not a completed experiment or official domain validation.

## Research question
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

## Complete before data collection
- [ ] Specify primary endpoint and analysis unit: Research question; hypothesis ID; novelty rating; validation status
- [ ] Sample-size rationale and paired/cluster-aware analysis
- [ ] Model IDs, versions and seeds
- [ ] Declare resource axes, matching tolerance and comparison direction
- [ ] Information/tool access and selection/aggregation rule
- [ ] Failure handling, uncertainty and missing-resource policy
- [ ] Ethics and data permissions
- [ ] Preregister or timestamp protocol where appropriate

## Interpretation
Extra candidate generation can explain an apparent advantage. Report a matched candidate-selection comparator and distinguish expert judgment from demonstrated scientific discovery.

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- Accelerating scientific discovery with Co-Scientist: https://www.nature.com/articles/s41586-026-10644-y
- A multi-agent system for automating scientific discovery: https://www.nature.com/articles/s41586-026-10652-y
