# Proposed evaluation plan: Finance and financial research

Not a completed experiment or official domain validation.

## Research question
Does an analyst–risk–review team provide better financial forecasts or document analysis than a comparable single-model workflow?

## Design
Use dated public filings or historical simulation tasks. Enforce point-in-time availability, predefine the prediction horizon and evaluate on forward-held-out periods. Keep any hypothetical transaction costs fixed.

## Candidate policies
1. One model analyzes a dated information packet.
2. Independent analyses are aggregated by a prespecified rule.
3. One model iterates analysis and risk checking with the same data and budget.
4. Specialist analyst and risk-review agents communicate under declared limits.

## Outcomes
- Forecast error, calibration or document-answer accuracy
- Risk-adjusted simulated outcomes if appropriate
- Sensitivity across periods and market regimes
- Tokens, data retrievals, tool executions, latency and hypothetical transaction costs

## Controls
- Prevent future-information leakage and retrospective strategy selection.
- Fix market data feeds and their timestamps; provide identical access.
- Compare against simple statistical or non-LLM references as well as sampled LLM policies.
- Treat simulated performance as research, not investment guidance or a guarantee.

## Complete before data collection
- [ ] Specify primary endpoint and analysis unit: Forecast ID; date cutoff; market regime; target; prediction error
- [ ] Sample-size rationale and paired/cluster-aware analysis
- [ ] Model IDs, versions and seeds
- [ ] Declare resource axes, matching tolerance and comparison direction
- [ ] Information/tool access and selection/aggregation rule
- [ ] Failure handling, uncertainty and missing-resource policy
- [ ] Ethics and data permissions
- [ ] Preregister or timestamp protocol where appropriate

## Interpretation
A workflow that sees more data or trades more often is not an isolated coordination comparison. Report resource differences, uncertainty across time and out-of-sample results.

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- TradingAgents: Multi-Agents LLM Financial Trading Framework (preprint): https://arxiv.org/abs/2412.20138
