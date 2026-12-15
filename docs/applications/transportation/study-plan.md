# Proposed evaluation plan: Transportation and traffic research

Status: proposed design, not a completed experiment.

## Question
Do multiple LLM planning agents improve simulated transport analysis beyond a resource-matched single-agent planner?

## Design
Use fixed historical or synthetic traffic scenarios with offline simulation and deterministic feasibility checks; include a non-LLM transport model.

## Candidate policies
1. One agent proposes an analysis or schedule.
2. Independent plans use the same simulator and ranking rule.
3. One agent iterates with the same simulation and time allowance.
4. Planning, demand and review agents coordinate offline.

## Outcomes
- Simulation-based delay
- Constraint violations
- Plan validity
- Simulator runs and elapsed time

## Controls
- Same demand traces and network
- Same simulation seeds
- Same objective functions

## Industry measure
Transport planners: feasible scenarios evaluated per staff-hour.

## Analysis unit
Scenario ID, demand seed, network version

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
No deployment to live traffic systems; offline simulation is not safety validation.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- LLMLight: Large Language Models as Traffic Signal Control Agents: https://arxiv.org/abs/2312.16044
