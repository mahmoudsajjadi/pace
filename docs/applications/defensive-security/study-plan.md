# Proposed evaluation plan: Defensive cybersecurity

Status: proposed design, not a completed experiment.

## Question
Do collaborating defensive analysts improve alert triage or evidence classification beyond matched independent analysis?

## Design
Use authorized, sanitized defensive alert records with a reference classification. Keep the task offline or in a controlled research environment; evaluate labels and evidence support rather than execution of adversarial actions.

## Candidate policies
1. One defensive analysis model reviews the alert evidence.
2. Independent classification candidates are combined by a fixed rule.
3. One model revises its classification with the same evidence and budget.
4. A triage, evidence-review and quality-check team communicates within the same budget.

## Outcomes
- Precision, recall and false-positive rate on fixed labels
- Calibration, abstention and analyst-rated evidence quality
- Processing time and failures
- Tokens, allowed read-only queries and analyst review effort

## Controls
- Use only authorized data and systems; remove secrets and personal identifiers.
- Keep evidence access and alert mix equal; split by incident to avoid leakage.
- Evaluate false alarms and missed detections separately.
- No claims about real-world security assurance without deployment-specific validation.

## Industry measure
Defensive security: verified alert classifications per analyst-hour.

## Analysis unit
Alert ID; incident cluster; reference label; predicted label; evidence support

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
A lower false-positive rate is not necessarily a benefit if recall deteriorates. Report the trade-off and the cost of additional verification.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- LLM-Based Agents for Cybersecurity: A Systematic Review of Architectures, Applications, and Open Challenges: https://www.mdpi.com/2624-800x/6/5/159
