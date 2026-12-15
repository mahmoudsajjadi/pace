# Proposed evaluation plan: Social science and agent-based simulation

Status: proposed design, not a completed experiment.

## Question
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

## Industry measure
Social research: reproducible scenario analyses per study budget.

## Analysis unit
Simulation run ID; seed; population spec; network; observed summary

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
This is a domain adaptation rather than a direct test of PACE accuracy statistics. A simulated population can have more plausible outputs without better empirical validity.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- Beyond static responses: multi-agent LLM systems as a new paradigm for social science research: https://www.nature.com/articles/s41599-026-08832-2
- Large language models empowered agent-based modeling and simulation: a survey and perspectives: https://www.nature.com/articles/s41599-024-03611-3
- Generative Agents: https://arxiv.org/abs/2304.03442
