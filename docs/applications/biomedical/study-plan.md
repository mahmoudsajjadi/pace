# Proposed evaluation plan: Bioinformatics and biomedical evidence

Not a completed experiment or official domain validation.

## Research question
Do specialized evidence-retrieval, extraction and verification agents improve the correctness of a biomedical evidence report at comparable resource budgets?

## Design
Use a frozen set of public tumor-variant or literature questions, with dated snapshots of approved evidence databases. Obtain a reference set from qualified curators and preserve source identifiers for every factual assertion.

## Candidate policies
1. A single model answers using the same frozen sources.
2. Independent evidence drafts aggregated using a fixed citation-verification procedure.
3. A single agent iterates retrieval and verification within the same query and token budget.
4. A coordinated retrieval, extraction and verifier team with identical source access.

## Outcomes
- Claim-level precision and completeness
- Citation entailment and source traceability
- Unsupported claims, omitted contradictory evidence and abstention quality
- Tokens, database queries, verifier calls, elapsed time and curator effort

## Controls
- Keep database versions and retrieval permissions fixed.
- Do not give the team extra databases without a matched-access comparison.
- Evaluate coverage and citation correctness separately; audit a blinded sample manually.
- Use public or appropriately authorized de-identified data; reports are research artifacts, not clinical advice.

## Complete before data collection
- [ ] Specify primary endpoint and analysis unit: Evidence question; reference claim; evidence ID; curator judgment
- [ ] Sample-size rationale and paired/cluster-aware analysis
- [ ] Model IDs, versions and seeds
- [ ] Declare resource axes, matching tolerance and comparison direction
- [ ] Information/tool access and selection/aggregation rule
- [ ] Failure handling, uncertainty and missing-resource policy
- [ ] Ethics and data permissions
- [ ] Preregister or timestamp protocol where appropriate

## Interpretation
A team may retrieve more evidence because it uses more queries. Compare retrieval opportunity and evidence quality separately before attributing gains to coordination.

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- VERITUM: An agentic workflow for complete, reproducible, and citation-verified evidence reports on tumor variants (preprint): https://www.medrxiv.org/content/10.64898/2026.12.06.26369774v1
- A multi-agent system for automating scientific discovery: https://www.nature.com/articles/s41586-026-10652-y
