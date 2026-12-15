# Proposed evaluation plan: Enterprise automation, ERP and knowledge work

Status: proposed design, not a completed experiment.

## Question
Do specialized enterprise agents complete more workflow tasks than a single agent using identical permissions and system resources?

## Design
Use synthetic or authorized sandbox enterprise tasks with explicit initial and target state. Require deterministic state verification and log human escalation.

## Candidate policies
1. One agent performs the workflow.
2. Independent candidate plans use the same validation rule.
3. One agent iterates within identical tool permissions and budgets.
4. Planner, system specialist and reviewer coordinate in a sandbox.

## Outcomes
- Correct final state
- Policy violations
- Escalation rate
- Latency, API cost and human handling time

## Controls
- Same roles and access rights
- Same initial state
- Same allowed mutations

## Industry measure
Enterprise operations: valid tasks completed per total cost including human escalation.

## Analysis unit
Task ID, state snapshot, expected result

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
No real financial transactions, live account changes or sensitive data in benchmark runs.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- WorkArena: How Capable are Web Agents at Solving Common Knowledge Work Tasks?: https://servicenow.github.io/WorkArena/
- OSWorld: https://os-world.github.io/
