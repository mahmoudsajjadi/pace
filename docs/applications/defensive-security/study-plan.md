# Proposed evaluation plan: Defensive cybersecurity

Not a completed experiment or official domain validation.

## Research question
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

## Complete before data collection
- [ ] Specify primary endpoint and analysis unit: Alert ID; incident cluster; reference label; predicted label; evidence support
- [ ] Sample-size rationale and paired/cluster-aware analysis
- [ ] Model IDs, versions and seeds
- [ ] Declare resource axes, matching tolerance and comparison direction
- [ ] Information/tool access and selection/aggregation rule
- [ ] Failure handling, uncertainty and missing-resource policy
- [ ] Ethics and data permissions
- [ ] Preregister or timestamp protocol where appropriate

## Interpretation
A lower false-positive rate is not necessarily a benefit if recall deteriorates. Report the trade-off and the cost of additional verification.

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- LLM-Based Agents for Cybersecurity: A Systematic Review of Architectures, Applications, and Open Challenges: https://www.mdpi.com/2624-800x/6/5/159
