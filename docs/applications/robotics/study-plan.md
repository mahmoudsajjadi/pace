# Proposed evaluation plan: Robotics and engineering

Status: proposed design, not a completed experiment.

## Question
Does inter-robot language-model communication improve planning quality compared with noncommunicating or centralized planning under comparable resources?

## Design
Start with safe simulation tasks, fixed initial states, robot capabilities and a shared evaluation environment. Separate language planning from physical execution and controller performance.

## Candidate policies
1. A centralized planner has all permissible observations.
2. Independent plan candidates use an identical feasibility checker.
3. One planner revises candidates with matched planning and simulator calls.
4. Distributed robot planners share messages under declared communication and computation limits.

## Outcomes
- Simulation task completion and plan feasibility
- Constraint violations and failed executions
- Planning latency, simulator calls and communication traffic
- LLM tokens, compute and separately measured execution energy if available

## Controls
- Keep actuator capability, sensor access, initial states and safety limits identical where appropriate.
- Use pooled versus partitioned observation comparisons to isolate information effects.
- Account separately for simulator/validator calls, communication and physical execution.
- Do not infer safe real-world operation from simulation performance.

## Industry measure
Robotics R&D: verified simulated plans per planning budget.

## Analysis unit
Scenario ID; simulator seed; robot capability; feasibility result

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
Coordination can be necessary for distributed sensing or control. Report that information structure explicitly rather than treating an infeasible single-agent comparator as a fair baseline.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- RoCo: Dialectic Multi-Robot Collaboration with Large Language Models: https://project-roco.github.io/
