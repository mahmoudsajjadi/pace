# Proposed evaluation plan: Literature review, libraries and evidence synthesis

Status: proposed design, not a completed experiment.

## Question
Does an agent team retrieve and synthesize more accurate research evidence than one agent with equivalent database and verification access?

## Design
Use a frozen document collection and expert-labeled literature questions. Assess evidence retrieval, attribution and synthesis independently.

## Candidate policies
1. One research assistant answers with citations.
2. Independent summaries use a fixed evidence-ranking rule.
3. One assistant iterates retrieval and correction with equal query and token allowances.
4. Search, extraction and citation-verification agents collaborate.

## Outcomes
- Document recall
- Claim-level citation entailment
- Unsupported synthesis
- Search calls and reviewer time

## Controls
- Same source corpus and access rights
- Same search date
- Same exclusion rules

## Industry measure
Research libraries: verified evidence answers per librarian-hour.

## Analysis unit
Question ID, source DOI, claim ID

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
Not a substitute for systematic-review protocols, screening or evidence appraisal.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- Language agents achieve superhuman synthesis of scientific knowledge (PaperQA2): https://arxiv.org/abs/2409.13740
