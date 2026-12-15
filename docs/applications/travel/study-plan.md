# Proposed evaluation plan: Travel, tourism and hospitality

Status: proposed design, not a completed experiment.

## Question
Do itinerary-planning agents improve feasibility and preference coverage compared with one planner with the same search resources?

## Design
Use a fixed synthetic or cached travel inventory with prices, times and user constraints. Verify itineraries independently for feasibility; do not make bookings.

## Candidate policies
1. One agent constructs a plan.
2. Independent plans are selected by a fixed feasibility rule.
3. One agent revises with equal query and time limits.
4. Transport, lodging and itinerary review agents coordinate.

## Outcomes
- Constraint satisfaction
- Preference coverage
- Cost deviation
- Search calls and runtime

## Controls
- Same inventory date and user requirements
- Same transport assumptions
- Same budget and verification tools

## Industry measure
Travel technology: feasible itineraries per service cost.

## Analysis unit
Scenario ID, inventory snapshot, itinerary ID

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
No actual booking or claim of current availability from static test data.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- GroupTravelBench: https://arxiv.org/abs/2605.25200
- TREK: https://arxiv.org/abs/2607.26977
