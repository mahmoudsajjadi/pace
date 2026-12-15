# Proposed evaluation plan: Education and intelligent tutoring

Status: proposed design, not a completed experiment.

## Question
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

## Industry measure
Educational technology: rubric-aligned feedback per educator-hour.

## Analysis unit
Student essays; rubric dimension; educator rating; student/classroom cluster

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
If independent drafts or private revision perform similarly, a stronger claim about the pedagogical value of agent communication is not supported by this comparison. If the team improves feedback at a comparable budget, report that specific outcome, not a general claim about learning.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- A Comparative Empirical Evaluation of Single-Agent and Multi-Agent LLM Prompting Strategies for Automated Formative Feedback in Education: https://www.suaspress.org/ojs/index.php/JIET/article/view/v1n2a05
- AI-Powered Educational Agents: Opportunities, Innovations, and Ethical Challenges: https://www.mdpi.com/2078-2489/16/6/469
- Simulating Classroom Education with LLM-Empowered Agents: https://aclanthology.org/2025.naacl-long.520/
