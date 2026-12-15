# Proposed evaluation plan: Manufacturing, Industry 4.0 and industrial engineering

Status: proposed design, not a completed experiment.

## Question
Do planning and scheduling agents find more feasible production plans than a single assistant or established optimizer at comparable budgets?

## Design
Use synthetic job-shop instances and frozen capacity constraints. Validate plans with an independent scheduling checker and include a conventional optimizer reference.

## Candidate policies
1. One model generates a plan.
2. Independent plans use the same feasibility checker.
3. One model iterates schedules with equal solver calls.
4. Planner, constraint reviewer and scheduler exchange proposed plans.

## Outcomes
- Feasibility
- Makespan and tardiness
- Constraint violations
- Solver time and token cost

## Controls
- Same machine calendars and job priorities
- Same objective weights
- Same solver access

## Industry measure
Industrial engineering: feasible schedules per planning-hour.

## Analysis unit
Instance ID, capacity scenario, schedule ID

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
Simulation only; no automatic machine control or safety certification.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- Adaptive task planning and coordination in multi-agent manufacturing systems using large language models: https://www.sciencedirect.com/science/article/pii/S0736584526000244
- A4PS: Agentic AI-assisted advanced planning and scheduling: https://www.sciencedirect.com/science/article/pii/S0278612526000154
