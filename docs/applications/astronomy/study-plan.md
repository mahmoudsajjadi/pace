# Proposed evaluation plan: Astronomy and astrophysics

Status: proposed design, not a completed experiment.

## Question
Do literature, catalog and analysis agents improve answers to astronomical data questions under comparable resources?

## Design
Use a fixed public catalog release and dated literature; define reference values and valid units before inference. Independently check generated analyses.

## Candidate policies
1. One astronomy assistant returns a sourced answer.
2. Independent answers use the same catalog-validation rule.
3. One assistant iterates queries with the same catalog access.
4. Catalog, literature and analysis agents exchange results.

## Outcomes
- Numerical error with units
- Correct object identification
- Reproducible analysis
- Query counts and elapsed time

## Controls
- Same catalog release
- Same cross-match radius and coordinate system
- Keep discovery claims separate from benchmark results

## Industry measure
Observatory data services: correct catalog analyses per analyst-hour.

## Analysis unit
Object ID, catalog version, measured property

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
No claim of new astronomical discovery without independent observation or validation.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- AstroMLab project and astronomy LLM resources: https://huggingface.co/AstroMLab
