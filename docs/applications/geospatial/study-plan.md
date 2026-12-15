# Proposed evaluation plan: GIS, geospatial AI and remote sensing

Status: proposed design, not a completed experiment.

## Question
Do spatial reasoning agents improve reproducibility of geospatial analysis compared with a single agent using the same GIS tools?

## Design
Use fixed public raster/vector datasets and spatial queries with deterministic GIS reference outputs; store analysis scripts and outputs.

## Candidate policies
1. One agent performs GIS analysis.
2. Independent spatial workflows use the same validity checks.
3. One agent iteratively repairs its workflow within the same tool budget.
4. Retrieval, spatial reasoning and validation agents coordinate.

## Outcomes
- Spatial query correctness
- Geometry and coordinate-system validity
- Reproducible outputs
- GIS calls and runtime

## Controls
- Identical CRS and geographic extent
- Same source-data versions
- Same spatial operators and tolerances

## Industry measure
GIS teams: correct reproducible analyses per staff-hour.

## Analysis unit
Spatial query ID, layer version, CRS

## Complete before running
- [ ] Primary endpoint and sample-size rationale
- [ ] Model versions and seeds
- [ ] Declared resource axes, tolerance, feasibility direction
- [ ] Equal information and tool access, aggregation rules
- [ ] Missing measurements, failures and uncertainty
- [ ] Ethics, data permissions and independent validation

## Interpretation
Avoid interpreting benchmark agreement as field validation; protect sensitive location data.

## Methods template (complete truthfully)
We compared [target policy] with [reference policies] on [task set]. Using the PACE protocol [cite only if actually used], we declared [resource axes and tolerance], recorded [observed resources and missing measurements], and controlled [information and tool access]. We estimated [domain endpoint and uncertainty] at the [analysis unit] level and retained [failure handling]. The comparison supports [specific conclusion within measured conditions]; it does not establish [unmeasured axes or causal claim].

## References
- PACE v2: https://arxiv.org/html/2611.17610v2
- GeoAgentic-RAG: A Multi-Agent framework for autonomous geospatial reasoning: https://doi.org/10.1016/j.jag.2026.105195
- GeoAgent: a hierarchical LLM-based multi-agent architecture for autonomous spatial analysis: https://doi.org/10.1080/13658816.2026.2624784
