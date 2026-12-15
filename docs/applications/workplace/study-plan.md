# Proposed evaluation plan: Human resources and workplace knowledge systems

Status: proposed design, not a completed experiment.

## Question
Does a multi-agent workplace-policy assistant produce more accurate sourced responses than a single assistant under the same information and review budget?

## Design
Use fictional or public policy questions with expert-approved references. Evaluate consistency and accessibility of answers, not applicant or employee ranking.

## Candidate policies
1. One policy assistant responds.
2. Independent responses use the same verification rule.
3. One assistant revises within equal query and token allowances.
4. Policy retrieval, interpretation and review agents exchange evidence.

## Outcomes
- Policy accuracy
- Citation correctness
- Consistency across paraphrases
- Human escalation and cost

## Controls
- Same policy version and jurisdiction
- Same employee context
- Evaluate aggregate error across test scenarios

## Industry measure
Workplace knowledge teams: correct policy answers per human review-hour.

## Analysis unit
Policy question ID, document version, reference clause

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
No hiring, promotion or individual employment decisions; use appropriate human and legal review.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- Mapping the use of large language models in hiring decisions: a scoping review: https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2026.1798519/full
