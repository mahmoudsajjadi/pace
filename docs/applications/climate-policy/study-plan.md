# Proposed evaluation plan: Climate research and public policy

Not a completed experiment or official domain validation.

## Research question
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

## Complete before data collection
- [ ] Specify primary endpoint and analysis unit: Policy question; scenario; evidence citation; uncertainty rating
- [ ] Sample-size rationale and paired/cluster-aware analysis
- [ ] Model IDs, versions and seeds
- [ ] Declare resource axes, matching tolerance and comparison direction
- [ ] Information/tool access and selection/aggregation rule
- [ ] Failure handling, uncertainty and missing-resource policy
- [ ] Ethics and data permissions
- [ ] Preregister or timestamp protocol where appropriate

## Interpretation
More perspectives or longer output can improve apparent completeness without better factual grounding. Use matched output constraints and independent evidence checks.

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- ClimatePolicyGen: A multi-agent framework for climate policy generation using multivariate and multimodal time series inputs: https://www.sciencedirect.com/science/article/pii/S2667305326000372
