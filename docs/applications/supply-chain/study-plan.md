# Proposed evaluation plan: Supply chain and operations research

Status: proposed design, not a completed experiment.

## Question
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

## Industry measure
Operations: feasible plans per optimization budget and analyst-hour.

## Analysis unit
Demand scenario; seed; cost; service level; constraint violations

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
A communication benefit can be real under local observations, but must be distinguished from access to better forecasts or globally available information.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- Agentic LLMs in the supply chain: towards autonomous multi-agent consensus-seeking: https://doi.org/10.1080/00207543.2025.2604311
- A4PS: Agentic AI-assisted advanced planning and scheduling: https://www.sciencedirect.com/science/article/pii/S0278612526000154
