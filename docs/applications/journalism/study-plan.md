# Proposed evaluation plan: Journalism, media and fact-checking

Status: proposed design, not a completed experiment.

## Question
Does an evidence-retrieval and verification team improve fact-check accuracy over a resource-matched single-model workflow?

## Design
Use public fact-check benchmark claims with dated source snapshots and gold evidence. Blind assessors to the method and include unanswerable claims.

## Candidate policies
1. One fact-checking agent retrieves evidence.
2. Independent verdicts use a fixed evidence-based rule.
3. One agent revises with equal search and verification budgets.
4. Retrieval, evidence and review agents communicate.

## Outcomes
- Verdict accuracy
- Evidence entailment
- Unsupported or missed claims
- Search calls and review time

## Controls
- Same corpus cutoff
- Same source permissions
- Keep publication labels out of prompts

## Industry measure
Newsrooms: correctly supported fact checks per editor-hour.

## Analysis unit
Claim ID, source snapshot, evidence ID

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
Do not publish generated claims without editorial verification; benchmark accuracy is not proof of truth in novel cases.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- Debating to verify: A robust and explainable multi-agent LLM system for fact-checking: https://www.sciencedirect.com/science/article/pii/S2405959526000883
