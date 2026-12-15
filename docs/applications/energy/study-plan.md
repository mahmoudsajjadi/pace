# Proposed evaluation plan: Energy systems and power engineering

Status: proposed design, not a completed experiment.

## Question
Do engineering-analysis agents produce more correct offline power-system reports than a single analyst agent with the same simulator access?

## Design
Use public synthetic power-system cases in an isolated simulator; evaluate prespecified calculation and documentation tasks against verified references.

## Candidate policies
1. One agent analyzes the case.
2. Independent report candidates use the same validator.
3. One agent revises using the same simulation limit.
4. Data, analysis and review agents collaborate offline.

## Outcomes
- Numerical agreement
- Constraint-report accuracy
- Invalid simulation rate
- Simulator calls and runtime

## Controls
- Same case version and assumptions
- Same simulator configuration
- Same validation access

## Industry measure
Utility R&D: verified offline studies per engineering-hour.

## Analysis unit
Case ID, simulator version, report artifact

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
No live-grid control, critical-infrastructure access or operational deployment; qualified engineers review results.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- Power Systems Agent Benchmark: https://arxiv.org/abs/2606.20950
