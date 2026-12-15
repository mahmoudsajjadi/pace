# Proposed evaluation plan: Social science and agent-based simulation

Not a completed experiment or official domain validation.

## Research question
Do interactions between simulated language-model agents improve the validity of an agent-based social model relative to noninteractive or conventional controls?

## Design
Define a social-science construct and comparison target before simulation. Use documented agent populations, interaction networks, seeds and external validation data. The experimental unit is often a simulation run, not a single generated utterance.

## Candidate policies
1. A conventional non-LLM agent-based or statistical reference model.
2. Independent LLM-generated responses under the same population assumptions.
3. A noninteractive LLM policy with matched observation and generation opportunities.
4. An interactive LLM society with a frozen network and communication policy.

## Outcomes
- Agreement with independent empirical patterns
- Sensitivity to agent profiles, prompts and network assumptions
- Distributional outcomes, stability and run-to-run variation
- Total simulation steps, agent calls, tokens and compute time

## Controls
- Keep agent count, simulated time and exogenous events comparable.
- Assess representativeness separately from language plausibility.
- Report multiple seeds; use run-level or cluster-aware inference.
- Do not treat simulated people as evidence of actual public opinion or behavior.

## Complete before data collection
- [ ] Specify primary endpoint and analysis unit: Simulation run ID; seed; population spec; network; observed summary
- [ ] Sample-size rationale and paired/cluster-aware analysis
- [ ] Model IDs, versions and seeds
- [ ] Declare resource axes, matching tolerance and comparison direction
- [ ] Information/tool access and selection/aggregation rule
- [ ] Failure handling, uncertainty and missing-resource policy
- [ ] Ethics and data permissions
- [ ] Preregister or timestamp protocol where appropriate

## Interpretation
This is a domain adaptation rather than a direct test of PACE accuracy statistics. A simulated population can have more plausible outputs without better empirical validity.

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- Beyond static responses: multi-agent LLM systems as a new paradigm for social science research: https://www.nature.com/articles/s41599-026-08832-2
- Large language models empowered agent-based modeling and simulation: a survey and perspectives: https://www.nature.com/articles/s41599-024-03611-3
