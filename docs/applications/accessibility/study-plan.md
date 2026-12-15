# Proposed evaluation plan: Human-computer interaction and accessibility

Status: proposed design, not a completed experiment.

## Question
Do multi-agent interface-review workflows detect more accessibility defects than a single model with the same automated checking tools?

## Design
Use public or synthetic interface examples with known accessibility issues and a frozen test suite. Have qualified reviewers adjudicate ambiguous results.

## Candidate policies
1. One reviewer analyzes each interface.
2. Independent reviews use the same consolidation rule.
3. One reviewer iterates under an equal inspection budget.
4. Interface, accessibility and evidence-review agents collaborate.

## Outcomes
- Verified defect recall and precision
- False-positive burden
- Test calls and review time
- User outcomes in separate studies

## Controls
- Same interface version
- Same test suite and permissions
- Same review criteria

## Industry measure
Product design: verified defects found per reviewer-hour.

## Analysis unit
Interface ID, issue ID, test result

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
Automated checks do not establish accessibility compliance or lived user experience.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- A11y LLM Eval: https://microsoft.github.io/a11y-llm-eval-report/index.html
- OSWorld: https://os-world.github.io/
