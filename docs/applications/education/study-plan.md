# Proposed evaluation plan: Education and intelligent tutoring

Not a completed experiment or official domain validation.

## Research question
Does a tutor–critic–assessor team improve feedback or learning outcomes beyond an equally resourced single-model tutor?

## Design
Compare feedback on the same anonymized or synthetic student essays, using a common rubric and frozen source materials. Randomize output presentation to blinded educators; group analyses by student or classroom when observations repeat.

## Candidate policies
1. One tutor produces feedback in a single pass (weak diagnostic baseline).
2. Independent tutor feedback drafts with a fixed selection or aggregation rule.
3. One tutor revises its own feedback using the same total token allowance, rubric and retrieval access.
4. Tutor, critic and assessor communicate under the same declared budget; retain separate logs.

## Outcomes
- Rubric-aligned feedback accuracy and actionable specificity
- Incorrect feedback and inappropriate hints
- Blinded educator ratings; actual learning gain and delayed retention only in a separately designed learner study
- Tokens, calls, retrieval queries, latency and educator review time

## Controls
- Use identical rubrics, student context and reference answers.
- Keep feedback length limits and assessment procedures comparable.
- Distinguish quality of generated feedback from measured improvement in student learning.
- Obtain appropriate consent and ethics approval for learner data; do not publish student records.

## Complete before data collection
- [ ] Specify primary endpoint and analysis unit: Student essays; rubric dimension; educator rating; student/classroom cluster
- [ ] Sample-size rationale and paired/cluster-aware analysis
- [ ] Model IDs, versions and seeds
- [ ] Declare resource axes, matching tolerance and comparison direction
- [ ] Information/tool access and selection/aggregation rule
- [ ] Failure handling, uncertainty and missing-resource policy
- [ ] Ethics and data permissions
- [ ] Preregister or timestamp protocol where appropriate

## Interpretation
If independent drafts or private revision perform similarly, a stronger claim about the pedagogical value of agent communication is not supported by this comparison. If the team improves feedback at a comparable budget, report that specific outcome, not a general claim about learning.

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- A Comparative Empirical Evaluation of Single-Agent and Multi-Agent LLM Prompting Strategies for Automated Formative Feedback in Education: https://www.suaspress.org/ojs/index.php/JIET/article/view/v1n2a05
- AI-Powered Educational Agents: Opportunities, Innovations, and Ethical Challenges: https://www.mdpi.com/2078-2489/16/6/469
