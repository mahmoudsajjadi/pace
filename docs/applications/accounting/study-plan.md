# Proposed evaluation plan: Accounting, audit and financial reporting

Status: proposed design, not a completed experiment.

## Question
Do extraction, reconciliation and review agents improve financial-document audit task accuracy over a single analyst with the same evidence?

## Design
Use public or synthetic financial statements with seeded known discrepancies and fixed reference answers. Keep document versions and review tools identical.

## Candidate policies
1. One assistant performs evidence reconciliation.
2. Independent findings use the same acceptance rule.
3. One assistant revises with equal calculator and document-query allowances.
4. Extraction, reconciliation and review agents collaborate.

## Outcomes
- Correct reconciliation
- Missed discrepancy rate
- False flags
- Human review time and resource use

## Controls
- Same documents and materiality rules
- Same arithmetic tools
- Same access restrictions

## Industry measure
Audit technology: correct evidence checks per reviewer-hour.

## Analysis unit
Engagement ID, line item, supporting evidence

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
No audit opinion, regulated financial advice or real client-data disclosure; independent professional review required.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- FinancialAuditBench: Benchmark Construction under Differential Privacy Using Real-World Priors: https://arxiv.org/abs/2609.32835
