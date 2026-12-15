# Proposed evaluation plan: Supply chain and operations research

Not a completed experiment or official domain validation.

## Research question
Does information sharing between language-model supply-chain agents improve decisions beyond independent agents or centralized optimization?

## Design
Use a reproducible inventory or logistics simulator with fixed demand scenarios, lead times, service constraints and initial inventories. Compare policies across common random scenarios.

## Candidate policies
1. A conventional operations-research heuristic or optimization reference.
2. Independent LLM decision policies observe each node’s local information.
3. A pooled-information reference and a resource-matched iterative decision policy.
4. Communicating nodes exchange observations and negotiate within a declared budget.

## Outcomes
- Total simulated cost and service level
- Stockouts, inventory variability and resilience across scenarios
- Scenario-level uncertainty and constraint violations
- Tokens, forecasts, optimization calls, decision latency and communication volume

## Controls
- Preserve the same demand draws and supply constraints.
- Report local versus global visibility and include pooled information when feasible.
- Give comparable forecasting and solver access; measure extra tool computation.
- Simulation does not establish operational effectiveness or safe autonomous deployment.

## Complete before data collection
- [ ] Specify primary endpoint and analysis unit: Demand scenario; seed; cost; service level; constraint violations
- [ ] Sample-size rationale and paired/cluster-aware analysis
- [ ] Model IDs, versions and seeds
- [ ] Declare resource axes, matching tolerance and comparison direction
- [ ] Information/tool access and selection/aggregation rule
- [ ] Failure handling, uncertainty and missing-resource policy
- [ ] Ethics and data permissions
- [ ] Preregister or timestamp protocol where appropriate

## Interpretation
A communication benefit can be real under local observations, but must be distinguished from access to better forecasts or globally available information.

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- Agentic LLMs in the supply chain: towards autonomous multi-agent consensus-seeking: https://doi.org/10.1080/00207543.2025.2604311
