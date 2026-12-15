# Proposed evaluation plan: Customer service, retail and e-commerce

Status: proposed design, not a completed experiment.

## Question
Do support-agent teams resolve more customer cases than a single tool-using agent with comparable policy and retrieval access?

## Design
Use simulated support dialogs and fixed order/account states with deterministic policy and final-state scoring. Preserve unsuccessful cases and escalations.

## Candidate policies
1. One support model handles the request.
2. Independent candidate plans use a fixed policy checker.
3. One support model revises with equal tools and turn limits.
4. Support, policy and review agents exchange messages.

## Outcomes
- Resolution rate
- Policy adherence
- Incorrect state changes
- Cost, latency and escalation time

## Controls
- Same user simulator and order state
- Same refund rules and tools
- Same success rubric

## Industry measure
Retail/support leaders: correctly resolved tickets per dollar and escalation load.

## Analysis unit
Case ID, initial state, terminal state

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
Use synthetic accounts only; no real purchases, refunds or account changes.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains: https://arxiv.org/abs/2406.12045
- CRMArena dataset: https://huggingface.co/datasets/Salesforce/CRMArena
