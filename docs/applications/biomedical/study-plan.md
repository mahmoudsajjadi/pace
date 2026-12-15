# Proposed evaluation plan: Bioinformatics and biomedical evidence

Status: proposed design, not a completed experiment.

## Question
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

## Industry measure
Biomedical informatics: correct traceable claims per curator-hour.

## Analysis unit
Evidence question; reference claim; evidence ID; curator judgment

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
A team may retrieve more evidence because it uses more queries. Compare retrieval opportunity and evidence quality separately before attributing gains to coordination.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- VERITUM: An agentic workflow for complete, reproducible, and citation-verified evidence reports on tumor variants (preprint): https://www.medrxiv.org/content/10.64898/2026.12.06.26369774v1
- PaperQA2: Language agents achieve superhuman synthesis of scientific knowledge: https://arxiv.org/abs/2409.13740
