# Proposed evaluation plan: Climate research and public policy

Status: proposed design, not a completed experiment.

## Question
Does a multi-perspective AI analysis team improve evidence-grounded policy assessments compared with an equally resourced single model?

## Design
Select historical, public policy analysis tasks and frozen climate and socioeconomic datasets. Establish a rubric with domain experts that evaluates evidence, uncertainty and trade-offs rather than agreement with a preferred policy.

## Candidate policies
1. One model analyzes the same data and scenario.
2. Independent analyses are aggregated using a fixed synthesis rule.
3. A single model iteratively checks assumptions under the same budget.
4. Environmental, economic and policy agents exchange assessments with equal source and model access.

## Outcomes
- Factual support and traceability to source data
- Explicit treatment of uncertainty and trade-offs
- Consistency across scenarios and expert-rated completeness
- Tokens, data queries, simulation/analysis calls and review time

## Controls
- Fix data vintage, scenarios and assumptions; record unavailable data.
- Report disagreements and avoid equating consensus with truth.
- Separate evidence quality from normative policy preferences.
- Model outputs are research support, not validated forecasts or authoritative policy decisions.

## Industry measure
Policy analysis: evidence-supported scenario reports per review-hour.

## Analysis unit
Policy question; scenario; evidence citation; uncertainty rating

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
More perspectives or longer output can improve apparent completeness without better factual grounding. Use matched output constraints and independent evidence checks.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- ClimatePolicyGen: A multi-agent framework for climate policy generation using multivariate and multimodal time series inputs: https://www.sciencedirect.com/science/article/pii/S2667305326000372
- GeoAgentic-RAG: https://doi.org/10.1016/j.jag.2026.105195
