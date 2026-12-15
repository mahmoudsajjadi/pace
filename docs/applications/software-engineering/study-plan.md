# Proposed evaluation plan: Software engineering and coding agents

Not a completed experiment or official domain validation.

## Research question
Do planner, coder and tester agents fix more software tasks than a single coding agent with the same tools and inference budget?

## Design
Evaluate isolated, authorized public repository tasks using fixed repository commits, dependency versions and hidden evaluation tests. Preserve patch artifacts and logs; record both accepted fixes and timeouts.

## Candidate policies
1. One coding agent attempts a patch in a fixed sandbox.
2. Independent patch candidates are selected by a fixed validation rule.
3. One agent performs iterative repair using identical test and tool allowances.
4. Planner, implementer and reviewer exchange messages with the same sandbox and budget.

## Outcomes
- Task resolution on held-out tests
- Regression failures and invalid patches
- Human code review quality on a blinded subset
- Input/output tokens, tool calls, test executions, CPU time and latency

## Controls
- Give all policies the same repository state, tests, runtime and edit permissions.
- Prevent leakage from held-out tests and distinguish test-time selection from final evaluation.
- Use identical dependency and timeout rules; include crashes in the denominator.
- Do not attribute gains from extra test executions to coordination alone.

## Complete before data collection
- [ ] Specify primary endpoint and analysis unit: Task ID; repository revision; patch hash; hidden test result
- [ ] Sample-size rationale and paired/cluster-aware analysis
- [ ] Model IDs, versions and seeds
- [ ] Declare resource axes, matching tolerance and comparison direction
- [ ] Information/tool access and selection/aggregation rule
- [ ] Failure handling, uncertainty and missing-resource policy
- [ ] Ethics and data permissions
- [ ] Preregister or timestamp protocol where appropriate

## Interpretation
Separate the architecture effect from better verification access. Report whether a team outperforms private repair or candidate selection under the measured constraints.

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- ChatDev: Communicative Agents for Software Development: https://aclanthology.org/2024.acl-long.810/
