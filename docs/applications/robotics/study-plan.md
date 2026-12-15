# Proposed evaluation plan: Robotics and engineering

Not a completed experiment or official domain validation.

## Research question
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

## Complete before data collection
- [ ] Specify primary endpoint and analysis unit: Scenario ID; simulator seed; robot capability; feasibility result
- [ ] Sample-size rationale and paired/cluster-aware analysis
- [ ] Model IDs, versions and seeds
- [ ] Declare resource axes, matching tolerance and comparison direction
- [ ] Information/tool access and selection/aggregation rule
- [ ] Failure handling, uncertainty and missing-resource policy
- [ ] Ethics and data permissions
- [ ] Preregister or timestamp protocol where appropriate

## Interpretation
Coordination can be necessary for distributed sensing or control. Report that information structure explicitly rather than treating an infeasible single-agent comparator as a fair baseline.

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- RoCo: Dialectic Multi-Robot Collaboration with Large Language Models: https://project-roco.github.io/
