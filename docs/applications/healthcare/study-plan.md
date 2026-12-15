# Proposed evaluation plan: Healthcare and clinical AI research

Not a completed experiment or official domain validation.

## Research question
Does a panel of language-model agents improve clinical reasoning compared with the same model using independent samples or private revision?

## Design
Use retrospective, public or properly authorized de-identified clinical vignettes with pre-established reference answers. Keep clinical inputs and allowed guideline versions constant. Have qualified clinicians assess responses blinded to architecture.

## Candidate policies
1. A single generalist model receives the full vignette.
2. Independent samples from the same model use a prespecified consensus rule.
3. One model revises its assessment using the same guideline access and resource limit.
4. A specialist-panel simulation shares opinions; log each call and final decision.

## Outcomes
- Reference-label agreement on retrospective cases
- Clinician-rated reasoning quality and harmful omissions
- Abstention, calibration and error by prespecified subgroup
- Token totals, reasoning counts when exposed, guideline queries, wall time and clinician review

## Controls
- Control information access; if specialists receive different evidence, include a pooled-evidence reference.
- Do not conflate expert role prompts with real clinical expertise.
- Count failures and unanswerable cases and separate diagnostic accuracy from safety.
- Obtain ethics and privacy approvals as needed; no patient-facing deployment or clinical validation is implied.

## Complete before data collection
- [ ] Specify primary endpoint and analysis unit: Clinical vignette ID; reference outcome; expert rating; safety flag
- [ ] Sample-size rationale and paired/cluster-aware analysis
- [ ] Model IDs, versions and seeds
- [ ] Declare resource axes, matching tolerance and comparison direction
- [ ] Information/tool access and selection/aggregation rule
- [ ] Failure handling, uncertainty and missing-resource policy
- [ ] Ethics and data permissions
- [ ] Preregister or timestamp protocol where appropriate

## Interpretation
A favorable benchmark result is a scoped research finding, not evidence of clinical safety, patient benefit or readiness for deployment. Resource parity does not replace clinical validation.

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- MDAgents: An Adaptive Collaboration of LLMs for Medical Decision-Making: https://proceedings.neurips.cc/paper_files/paper/2024/hash/90d1fc07f46e31387978b88e7e057a31-Abstract-Conference.html
