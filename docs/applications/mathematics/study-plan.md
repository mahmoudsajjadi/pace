# Proposed evaluation plan: Mathematics and formal reasoning

Status: proposed design, not a completed experiment.

## Question
Do collaborating proof agents solve more formal problems than a single prover with comparable search and checker access?

## Design
Use a held-out formal problem set with a fixed proof-assistant environment; accept proofs only after independent machine verification.

## Candidate policies
1. One model proposes a proof.
2. Independent proof attempts use the same checker and selection rule.
3. One model iteratively repairs its proof within the same allowance.
4. Proposer, critic and proof-checking agents collaborate.

## Outcomes
- Verified proof success
- Invalid-proof rate
- Checker invocations
- Inference tokens and elapsed time

## Controls
- Same theorem library version
- Same timeout
- No leakage from held-out solutions

## Industry measure
Formal verification teams: accepted proofs per compute-hour.

## Analysis unit
Theorem ID, library version, verifier result

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
Do not equate fluent informal explanations with checked proofs; report unresolved problems.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- miniF2F formal mathematics benchmark: https://github.com/facebookresearch/minif2f
- Ax-Prover: a deep reasoning agentic framework for theorem proving: https://iopscience.iop.org/article/10.1088/2632-2153/ae9452/meta
