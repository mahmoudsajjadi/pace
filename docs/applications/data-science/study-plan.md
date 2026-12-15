# Proposed evaluation plan: Data science, statistics and analytics

Status: proposed design, not a completed experiment.

## Question
Do planner, analyst and reviewer agents produce more correct data analyses than a single agent using the same data and execution resources?

## Design
Use fixed public datasets and held-out analytical tasks, with a deterministic answer or reproducible reference analysis. Run in a versioned sandbox.

## Candidate policies
1. One agent writes and runs analysis.
2. Independent notebooks are selected using a fixed rubric.
3. One agent iterates code with equal execution and token limits.
4. Planner, analyst and reviewer agents collaborate.

## Outcomes
- Answer correctness
- Reproducible notebook execution
- Statistical errors
- Execution calls and wall time

## Controls
- Same dataset and environment
- No test answer access
- Same permitted packages and execution time

## Industry measure
Analytics teams: correct reproducible reports per analyst-hour.

## Analysis unit
Task ID, dataset hash, output artifact

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
Correct code execution alone does not establish sound inference; check analysis assumptions.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- DSBench: How Far Are Data Science Agents from Becoming Data Science Experts?: https://arxiv.org/abs/2409.07703
- DSAgentBench: https://arxiv.org/abs/2608.10366
