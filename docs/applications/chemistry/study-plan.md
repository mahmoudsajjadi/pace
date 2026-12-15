# Proposed evaluation plan: Chemistry and computational chemistry

Status: proposed design, not a completed experiment.

## Question
Does a chemistry literature and calculation team answer benchmark questions more reliably than a single tool-using model?

## Design
Use curated nonhazardous chemical-property and literature questions with known reference answers. Freeze the source corpus and calculation tools; have chemists review the outputs without seeing the architecture.

## Candidate policies
1. One chemistry assistant answers with the permitted sources.
2. Independent answers are selected using the same property-checking rule.
3. One assistant revises with identical retrieval and calculation limits.
4. Literature, calculation and review agents exchange evidence.

## Outcomes
- Property-answer error
- Citation entailment
- Abstention on unsupported questions
- Tokens, calculation calls and expert review time

## Controls
- Same property units and molecular identifiers
- Same source and calculation version
- No extra verification access for the team

## Industry measure
Research informatics team: benchmark verified answers per analyst-hour.

## Analysis unit
Question ID, property, units, source version

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
Restrict evaluation to safe literature and property-analysis tasks; no autonomous synthesis or hazardous procedures.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- ChemCrow: Augmenting large language models with chemistry tools: https://www.nature.com/articles/s42256-024-00832-8
- Coscientist: Autonomous chemical research with large language models: https://www.nature.com/articles/s41586-023-06792-0
