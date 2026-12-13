# Resource-aware comparative evaluation reporting : candidate consensus proposal

Status: consultation draft. No conference has endorsed this proposal. Applicable to empirical central claims comparing inference-time AI strategies where budget or resource differences could materially affect conclusions. Not all research needs PACE. Theory-only papers and unrelated comparisons may explain non-applicability. Equivalent software and methods allowed, no forced citations, no arbitrary score threshold. Current official references: https://neurips.cc/public/guides/PaperChecklist ; https://icml.cc/Conferences/2027/AuthorInstructions ; https://iclr.cc/Conferences/2027/AuthorGuidelines ; https://aaai.org/conference/aaai/aaai-27/submission-instructions/ . Review current year and applicable venue policies before submission.

## Exact proposed checklist item

**Resource-aware comparative evidence (when applicable).** For central empirical claims of improvement in inference-time AI systems, have the authors described the compared policies, relevant inference resources and measurement limits, and explained whether additional resources could account for the observed improvements? Where the claim requires matching or a frontier, have they provided sufficiently strong justified reference policies, declared resource constraints and their verification, support limits, and uncertainty? Yes / Partial / No / N/A; provide manuscript locations and explanation. A negative answer is not an automatic rejection; evaluate the actual scope of the claim. A descriptive quality-cost tradeoff need not demonstrate a causal architecture gain.

## Minimum portable disclosure

Task and score direction; target/reference policies, model versions, evidence/tool access; relevant resources with per-arm measured/estimated/not recorded/N/A and methods; model calls distinct from independent trajectories; selection protocol; resource axis, unit, aggregation, ceiling/tolerance, measurement evidence; matched vs shared ceiling vs unmatched design; pairing, repeats, failures; uncertainty method and limitations; reference support; claim scope. A PACE Card is one way to satisfy this. The toolkit generates a draft, but a reviewer must assess underlying evidence. Allow equivalent report formats, confidential safe aggregate evidence, and justified proprietary measurement limitations. Never require citation to a specific paper as a condition of acceptance. Cite research/software actually used or discussed, consistent with venue rules.

## Scientific evidence packet and milestones

1. Reproduce v2 with exact data/code hashes and distinguish the corpus categories. Publish a correction if warranted. Run independent reference implementation against known-answer fixtures; resolve discrepancies openly. Do not silently change historical results.
2. Validate uncertainty coverage with independent statistician: paired binary outcomes, clustered repeated trajectories, policy selection, sparse disagreement, frontier support and resource uncertainty. Define acceptable coverage and power with justified simulation sample sizes; report failures; no confirmatory use of uncalibrated intervals.
3. Recruit at least three independent labs with diverse models, tasks and positions on coordination. Preregister strong positive, negative and placebo controls. Include resource-limited and proprietary cases. Publish per-item data when permissible and aggregate alternative otherwise.
4. Conduct the eight-case synthetic feasibility pilot in this kit, then design a larger preregistered study with public/consented manuscripts and independent reviewer panels. Evaluate completeness, false flags, missed issues, completion time, reviewer agreement and whether the scope of conclusions improves. Include N/A controls, cases with positive gains and legitimate missing resources. Two-rater pilot is descriptive only; assess dependency and order in the larger design. Do not use confidential submissions or unapproved reviewer AI.
5. Form an open working group, invite proponents and skeptics, declare author conflicts, publish versioned spec, change process and minority positions. Independent chairs and external implementation tests are stronger evidence than stars. Consider licensing of normative text and conformance fixtures with contributor agreement.
6. Seek an optional workshop pilot, followed by a venue-recommended appendix, then a scoped requirement if burden and validity support it. Conference organizers, not repository maintainers, decide policy. Avoid submission templates that falsely indicate official endorsement.

## Venue routes

- ICML: position-paper argument about the general methodological gap, supported by evidence and alternatives; current author instructions: https://icml.cc/Conferences/2027/AuthorInstructions . Do not confuse paper acceptance with policy approval.
- ICLR: seek next appropriate cycle/workshop; 2027 main submission dates in official author guidance are already past on Dec 13, 2026. Respect review and anonymity rules.
- AAAI: propose a narrowly scoped reproducibility checklist clarification in a future cycle after pilot, via the relevant official committee; current submission instructions do not mandate PACE.
- NeurIPS: build on its existing required checklist, which addresses compute resources for reproducibility; proposed addendum distinguishes fairness of comparative claims from ability to reproduce total compute. Approach evaluation/workshop communities with independently validated evidence.

## Draft consultation email (do not send automatically)

Subject: Consultation on resource-aware comparative evaluation reporting

Dear [committee / workshop organizers],

We are investigating how reporting of inference-time resources can better support scientific claims about AI architectures. Existing reproducibility requirements disclose computational conditions, but some comparative gains are difficult to interpret without appropriate reference policies and resource matching. We propose an optional, technology-neutral checklist pilot for applicable empirical claims, allowing equivalent implementations and justified missing measurements.

We would welcome feedback on the scope, author/reviewer burden, and validation design. The attached draft distinguishes descriptive tradeoffs, matched pairwise results, measured frontiers, and causal claims. PACE is one candidate implementation; we do not request required use of any package or citation. We will share independent pilot results, including unfavorable outcomes, before proposing any formal policy change.

Best, [research team]

## Decision gates (proposed; not empirical targets)

- Stage A: public versioned draft plus reproducible examples and meaningful external feedback.
- Stage B: independently replicated statistical validation plus independent implementation agreement.
- Stage C: pilot with measured reviewer burden and completeness, no systematic penalty for unavailable proprietary measurements.
- Stage D: independent consensus and optional venue pilot. Revise based on evidence.
- Stage E: only if organizers approve, scoped reporting requirement, equivalent methods allowed. Document policy by year and venue. Never call it mandatory before a published official decision.

## Ten-year citation objective

Track unique independent papers that cite original paper vs portfolio; classify methodological use, software, benchmark, replication, critique/background. Track actual upstream integrations, reproducible public disclosures, independent labs and repeat users. Do not sum overlapping databases. 5,000 citations is an aspirational target, not forecast. Research adoption and truthful attribution precede citation count. Avoid citation clubs or coercion. If by the next year new users are mostly the project author, focus on usefulness and scientific gaps rather than more SEO pages.
