# Proposed evaluation plan: Psychology and behavioral science

Status: proposed design, not a completed experiment.

## Question
Does interaction among simulated language agents improve agreement with held-out behavioral observations beyond independent simulations?

## Design
Use published aggregate behavioral data and prespecified response distributions. Compare interactive and independent simulations with equal observation windows and prompts.

## Candidate policies
1. One model generates a response distribution.
2. Independent simulated participants are aggregated.
3. One model generates iterative simulations within the same allowance.
4. Simulated participants exchange messages under a fixed scenario.

## Outcomes
- Distribution error
- Held-out behavioral agreement
- Sensitivity to prompts
- Tokens and simulation runtime

## Controls
- Same demographic information and scenario
- Equal simulated population sizes
- Same sampling rules

## Industry measure
Behavioral research: reproducible simulation results per study budget.

## Analysis unit
Scenario ID, aggregate statistic, simulation seed

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
Do not infer real psychological states or substitute simulations for consented human studies.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- Generative Agents: Interactive Simulacra of Human Behavior: https://arxiv.org/abs/2304.03442
- Stanford HAI: Simulating Human Behavior with AI Agents: https://hai.stanford.edu/policy/simulating-human-behavior-with-ai-agents
