# Proposed evaluation plan: Semiconductors and electronic design automation

Status: proposed design, not a completed experiment.

## Question
Do LLM design-review agents improve small digital design tasks compared with an equally resourced single coding agent?

## Design
Use small public digital logic exercises with a fixed open verification environment. Compare functional test and synthesis results to independently defined references.

## Candidate policies
1. One agent produces a candidate design.
2. Independent candidates use the same functional test procedure.
3. One agent iteratively repairs the design within the same test and runtime budget.
4. Designer, verification and review agents collaborate.

## Outcomes
- Functional pass rate
- Constraint violations
- Test and synthesis calls
- Runtime and token cost

## Controls
- Same library, simulator and tool versions
- Same held-out tests
- Same hardware limits

## Industry measure
EDA teams: verified small design tasks per engineering-hour.

## Analysis unit
Design task ID, tool version, test result

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
Limit to benign open digital logic examples; benchmark success is not silicon sign-off.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- ChipBench: A Next-Step Benchmark for Evaluating LLM Performance in AI-Aided Chip Design: https://arxiv.org/abs/2601.21448
