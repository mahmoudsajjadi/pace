# Proposed evaluation plan: Law and legal reasoning

Not a completed experiment or official domain validation.

## Research question
Does multi-agent legal debate improve supported legal reasoning over a resource-matched single-model policy?

## Design
Use public legal reasoning tasks or properly licensed document sets with a fixed jurisdiction and law-as-of date. Evaluate outputs using reference answers and qualified legal reviewers; record exact cited authorities.

## Candidate policies
1. One model analyzes the same legal question and corpus.
2. Independent analyses are selected or aggregated using a fixed rubric.
3. One model revises its legal analysis using identical retrieval and token budgets.
4. Argument, counterargument and synthesis agents communicate with the same authorities.

## Outcomes
- Task-specific legal reasoning accuracy
- Citation validity, jurisdiction relevance and authority support
- Unsupported legal propositions, omissions and abstention
- Tokens, search calls, documents examined, latency and reviewer time

## Controls
- Freeze applicable jurisdiction, time and source corpus.
- Verify citations against actual sources; do not reward plausible fabricated case names.
- Keep reference answers and legal review blinded to system identity.
- Do not claim this benchmark substitutes for licensed legal judgment; protect privileged material.

## Complete before data collection
- [ ] Specify primary endpoint and analysis unit: Legal task ID; jurisdiction; source date; citation support
- [ ] Sample-size rationale and paired/cluster-aware analysis
- [ ] Model IDs, versions and seeds
- [ ] Declare resource axes, matching tolerance and comparison direction
- [ ] Information/tool access and selection/aggregation rule
- [ ] Failure handling, uncertainty and missing-resource policy
- [ ] Ethics and data permissions
- [ ] Preregister or timestamp protocol where appropriate

## Interpretation
If a team accesses more legal sources, separate information advantages from communication benefits. Report jurisdiction-specific limitations.

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- L-MAD: A Systematic Evaluation of Multi-Agent Debate Structures in Legal Reasoning: https://proceedings.mlr.press/v356/nguyen26a.html
- LegalBench: A Collaboratively Built Benchmark for Measuring Legal Reasoning in Large Language Models: https://proceedings.neurips.cc/paper_files/paper/2023/hash/89e44582fd28ddfea1ea4dcb0ebbf4b0-Abstract-Datasets_and_Benchmarks.html
