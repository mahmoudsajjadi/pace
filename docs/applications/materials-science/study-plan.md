# Proposed evaluation plan: Materials science and engineering

Status: proposed design, not a completed experiment.

## Question
Do specialized materials agents improve the selection of candidates beyond an equally resourced single-model search?

## Design
Use a frozen public materials-property dataset and fixed candidate set; score predictions against withheld measurements or prespecified simulation results.

## Candidate policies
1. One assistant ranks existing candidates.
2. Independent rankings are combined using a frozen rule.
3. One assistant iterates predictions with equal simulation access.
4. Retrieval, property-prediction and ranking agents exchange evidence.

## Outcomes
- Held-out property error
- Top-k recall
- Invalid candidate rate
- Simulation count, CPU/GPU time and inference cost

## Controls
- Identical candidate pool
- Identical simulator settings
- No test-label access during ranking

## Industry measure
Materials R&D: verified candidates per simulation-hour.

## Analysis unit
Material ID, property, simulation version

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
Predicted properties require independent experimental validation; avoid treating generated candidates as discoveries.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- Hierarchical Multi-agent Large Language Model Reasoning for Autonomous Functional Materials Discovery (MASTER): https://arxiv.org/abs/2512.13930
