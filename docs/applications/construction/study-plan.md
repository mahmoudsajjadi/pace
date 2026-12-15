# Proposed evaluation plan: Architecture, construction and BIM

Status: proposed design, not a completed experiment.

## Question
Does a team of BIM retrieval and checking agents answer building-model questions more accurately than one agent with the same IFC tools?

## Design
Use public or synthetic IFC models and prespecified quantity and schema queries. Compare answers to independently computed references.

## Candidate policies
1. One BIM assistant performs the query.
2. Independent responses use the same schema validator.
3. One assistant iteratively corrects results with identical tool access.
4. Retrieval, schema and review agents coordinate.

## Outcomes
- Quantity error
- Valid IFC references
- Missing object rate
- Tool calls and analyst time

## Controls
- Same IFC version and project state
- Same allowed geometry operations
- Same unit conversions

## Industry measure
AEC firms: verified model queries per professional-hour.

## Analysis unit
Model ID, IFC release, query ID

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
No building-code certification or structural safety claims from the benchmark.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- Multi-agent framework for schema-guided reasoning and tool-augmented interaction with IFC models: https://doi.org/10.1016/j.autcon.2026.106888
