# PACE: Parity-Aware Compute Evaluation

**Are your AI agents better, or just using more compute?**

PACE is an open-source Python toolkit (`pace-eval`) and proposed evaluation protocol for comparing multi-agent and reasoning architectures against resource-aware single-agent baselines. Audit existing logs, check token parity, and export reproducible LaTeX evaluation cards without running new inference.

[Try in Browser (PACE Studio)](https://huggingface.co/spaces/sajjadi/pace-studio) · [Documentation](https://mahmoudsajjadi.github.io/pace/) · [Paper (arXiv:2611.17610)](https://arxiv.org/abs/2611.17610) · [PyPI (`pace-eval`)](https://pypi.org/project/pace-eval/) · [ICML / ICLR Rebuttal Kit](https://mahmoudsajjadi.github.io/pace/rebuttal-kit/)

<!-- PACE-EXPLORER:START -->
[![Interactive PACE explorer: compare the same synthetic agent against greedy, token-matched and stronger references](docs/assets/pace-readme-banner.png)](https://mahmoudsajjadi.github.io/pace/explore/)

**[Try the interactive demo](https://mahmoudsajjadi.github.io/pace/explore/)** · [Check your logs](https://mahmoudsajjadi.github.io/pace/preflight/) · [Plan an experiment](https://mahmoudsajjadi.github.io/pace/explore/#planner) · [Prepare a paper](https://mahmoudsajjadi.github.io/pace/rebuttal-kit/)

Explore a synthetic comparison in your browser with no installation, inference, or API key needed. The demonstration is educational, not an empirical benchmark or a scientific certification.
<!-- PACE-EXPLORER:END -->

## Quickstart (Offline, Python 3.10+, No API Key Required)

Install `pace-eval` from PyPI (`v0.3.1` includes `pace demo`, `pace compare-logs`, `pace input-templates`, and `pace check-disclosure`):

```bash
pip install pace-eval
```

Run an offline synthetic comparison and export a LaTeX Evaluation Card + JSON report:

```bash
pace demo --out pace-demo
```

Or compare two existing evaluation logs in Python:

```python
import pace

result = pace.compare(
    "target.csv",
    "reference.csv",
    baseline_category="C",
    matched_resource="tokens",
    on_unmatched="raise",
    strict_category=True,
)
print(result.summary())
result.to_latex("pace_card.tex")
```

Category C requires measured resources and a declared matching tolerance. Missing resources are preserved as unreported rather than zero. This call produces a pairwise comparison; use `pace frontier` for measured self-consistency frontier gaps.

## Choose Your Workflow

| Goal | Start here |
|---|---|
| Explore without installing | [PACE Studio (Browser)](https://huggingface.co/spaces/sajjadi/pace-studio) or [Local Input Preflight](https://mahmoudsajjadi.github.io/pace/preflight/) |
| Compare existing CSV / JSONL logs | `pace compare-logs --dry-run` or [`examples/compare_existing_csv.py`](examples/compare_existing_csv.py) |
| Import Inspect AI or LiteLLM logs | [`examples/inspect_parity/`](examples/inspect_parity/) and `pace.integrations.PaceLogger` |
| Size a token-equated baseline | `pace pool-size --agents 4 --rounds 3 --prompt-tokens 400 --msg-tokens 100` |
| Prepare a paper appendix or rebuttal | [Appendix & Rebuttal Kit](https://mahmoudsajjadi.github.io/pace/rebuttal-kit/) and [`docs/reporting/REPORTING_ADDENDUM.md`](docs/reporting/REPORTING_ADDENDUM.md) |
| Review definitions, limitations, or FAQ | [Definitions & Metrics](https://mahmoudsajjadi.github.io/pace/metrics/) · [FAQ & Limitations](https://mahmoudsajjadi.github.io/pace/faq/) |
| Reproduce the published paper | [`REPRODUCIBILITY_COOKBOOK.md`](REPRODUCIBILITY_COOKBOOK.md) |

---

## Research Paper & Provenance

**PACE: More Agents, More Samples, or More Thinking? Untangling Coordination, Ensembling, and Test-Time Compute in Multi-Agent LLMs**

**Author:** Seyed Mahmoud Sajjadi Mohammadabadi  
**Affiliation:** Department of Computer Science and Engineering, University of Nevada, Reno  
**Correspondence:** `mahmoud.sajjadi@unr.edu`  
**Status:** Preprint under peer review ([arXiv:2611.17610](https://arxiv.org/abs/2611.17610), v2 revised November 22, 2026; [HTML version](https://arxiv.org/html/2611.17610v2)). No conference endorsement or certification is claimed.  
**Assets:** Visual Cheatsheet: [`docs/assets/pace_cheatsheet.pdf`](docs/assets/pace_cheatsheet.pdf) | Local Workbench: [`docs/workbench.html`](docs/workbench.html) | Citation Guide: [How to Cite PACE](https://mahmoudsajjadi.github.io/pace/cite/)

[![arXiv:2611.17610](https://img.shields.io/badge/arXiv-2611.17610-b31b1b.svg)](https://arxiv.org/abs/2611.17610)
[![Upvote on Hugging Face](https://img.shields.io/badge/🤗_Upvote_Paper-Hugging_Face_Daily_Papers-ffd21e.svg)](https://huggingface.co/papers/2611.17610)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Data: CC BY 4.0](https://img.shields.io/badge/Data-CC%20BY%204.0-lightgrey.svg)](https://doi.org/10.5281/zenodo.24286397)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-brightgreen.svg)](https://www.python.org/downloads/)
[![CI Verification](https://img.shields.io/badge/CI-Offline%20Verification-success.svg)](.github/workflows/ci_pytest.yml)
[![Zenodo DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24286397.svg)](https://doi.org/10.5281/zenodo.24286397)
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/mahmoudsajjadi/pace/blob/main/notebooks/audit_your_log.ipynb)

**Reproducible offline verification.** After installing `pace-eval`, run `python scripts/verify_release_offline.py` and inspect the local PACE Workbench with `python -m pace workbench --serve --no-browser` (see [`REPRODUCIBILITY_COOKBOOK.md`](REPRODUCIBILITY_COOKBOOK.md)). The controlled experiments (`llama3.1:8b` served by Ollama, about 4.9 GB) run on a single 12 GB consumer GPU.

Official replication repository, audited contrast ledger (`9` primary studies, `516` unique multi-agent configurations from `531` raw extracted rows, `834` contrast records), `pace` CLI and evaluation toolkit (legacy aliases: `cme`, `mae-eval`), and zero-dependency browser workbench (**PACE Studio**) for Parity-Aware Compute Evaluation.

**Licences.** Code (`pace/`, `pace_lab/`, `cme/`, `mae_eval/`, `scripts/`): Apache-2.0 (`LICENSE`). Dataset files (`data/`, and external archives on Hugging Face and Zenodo `10.5281/zenodo.24286397`): CC-BY-4.0.

<p align="center">
  <img src="docs/assets/pace_workflow_loop.gif" width="880" alt="How to audit your own multi-agent logs with PACE in 3 steps">
</p>
<p align="center"><sub><b>PACE in 3 steps</b> · <a href="docs/assets/pace_workflow_loop.mp4">Workflow 1080p MP4</a> · <a href="docs/assets/pace_concept_loop.gif">20s Concept Loop</a> · <a href="docs/assets/pace_explainer.gif">60s Explainer</a> · <a href="https://huggingface.co/spaces/sajjadi/pace-studio">Try PACE Studio</a></sub></p>

---

## Abstract & Canonical Findings

Multi-agent language model evaluations often compare communicating systems against a single greedy pass, confounding inter-agent coordination with independent sampling and expanded test-time compute. We introduce **Parity-Aware Compute Evaluation (PACE)**, which classifies single-agent baselines on a four-category ladder (**Category A**: single greedy pass $k=1$; **Category B**: noncommunicating sampled baseline; **Category C**: resource-matched or shared-ceiling baseline; **Category D**: compute-cost Pareto frontier), audits a **resource vector with six dimensions**

$$\mathbf{R} = \langle R_{\text{reason}}, R_{\text{token}}, R_{\text{cost}}, R_{\text{lat}}, R_{\text{sample}}, R_{\text{sys}} \rangle,$$

enforces directional resource feasibility, and measures the frontier gap relative to single-agent self-consistency at parity in tokens.

### Extracted Corpus & Empirical Synthesis

- **Canonical Denominators:** From `12` studies considered across two stages (`5` initial studies and `7` screened candidates: `4` included, `3` excluded), the included corpus comprises **`9` primary studies**, **`516` unique multi-agent configurations** (`531` raw extracted rows minus `15` baseline-only rows), and **`834` baseline-specific contrast records** (`358` Category A, `360` Category B, `114` Category C, and `2` Category D Pareto contrasts; **`474` combined Category B/C contrasts** across `8` studies; **`156` shared-ceiling contrasts**; **`318` paired Category A/B contrasts** across **`72` unique baseline cells**).
- **Single-Pass vs. Compute-Controlled Categories:** Mean accuracy differences are **`-0.032`** against Category A (`358` contrasts; `-0.005` omitting Zhang et al., who supply `180` configurations), **`-0.051`** against Category B (`360` contrasts), and **`-0.012`** against Category C (`114` contrasts). Across combined Category B/C (`474` contrasts, `8` studies), the unweighted contrast mean is **`-0.042`**, with exploratory three-level REML log odds $\hat\beta = \mathbf{-0.195}$ (CR2 95% CI `[-0.323, -0.067]`; 95% study-mean prediction interval `[-0.515, +0.125]`).
- **Consistency Across Studies:** Multi-agent systems fail to lead in **`74%`** (`352` of `474`) of Category B/C contrasts, feasible baselines match or beat them in **`36%`** (`171` of `474` directionally feasible; `56` below `-1.96 SE`; `69%` or `356` of `516` unique configurations across Categories A/B/C), and **`8 of 9`** study means are nonpositive (sole positive exception: Wunderlich et al. at **`+0.020`** at stated configurations on MMLU-Pro, compute not matched).
- **Sampling Gap ($\Delta_{\text{gap}}$):** Across `5` dual-baseline studies (`318` pairs spanning `72` unique baseline cells, `64 of 72` negative), switching from greedy to sampled baselines lowers accuracy differences by **`-0.038`** weighted equally by study (**`-0.028`** across pairs; **`-0.036`** across the `72` unique cells; cell-level REML $\hat\beta = \mathbf{-0.178}$, CR2 95% CI `[-0.347, -0.009]`).
- **Controlled Open-Weight Experiment (`llama3.1:8b` via Ollama):**
  - **Shared-evidence MMLU-Pro (`n=250`):** Vanilla debate (`−0.015` frontier gap, `0.567` vs. `0.581` frontier) and Mixture-of-Agents (`−0.072` frontier gap) do not clear the equal-token self-consistency frontier under Holm correction.
  - **Complementary Hidden Profile split-view control (`n=200`):** Split-view debate exceeds the split-view independent-voting frontier (`+0.073` frontier gap, `0.182` vs. `0.109`, Holm-adjusted `p = 0.007`), while trailing content-mismatched placebo debate (`0.248`) and four-choice chance (`0.250`).

---

## Repository Structure

```text
├── .github/                   # CI workflows & study-contrast issue template (add_study_contrast.yml)
├── cme/                       # Legacy CLI/API aliases preserved for backwards compatibility
├── data/                      # Baseline tier contrasts CSV, k9 REML JSON & moderator synthesis JSON
├── docs/                      # Project landing page (index.html), workbench, playbooks, blog & visual assets
├── examples/                  # Offline examples (inspect_parity/) and pinned public-trace case studies (Wunderlich, MAST)
├── mae_eval/                  # Legacy resource tracker/auditor package aliases
├── notebooks/                 # Interactive Colab/Jupyter notebooks (audit_your_log.ipynb, cme_quickstart.ipynb)
├── pace/                      # Standalone PACE CLI, importers (incl. Inspect AI), examples & browser Studio
├── pace_lab/                  # Controlled experiment runner, clients, data loaders & graders
├── scripts/                   # Offline release verification script (verify_release_offline.py)
├── tests/                     # pytest suite (public API, LiteLLM logger, Inspect parity, case-study code; offline)
├── CITATION.cff               # Citation File Format metadata
├── LICENSE                    # Apache-2.0 code license
├── RELEASE_MANIFEST.json      # File inventory manifest
├── REPRODUCIBILITY_COOKBOOK.md# Local workbench & offline verification guide
├── llms.txt                   # Machine-readable project overview
└── pyproject.toml             # PEP 621 package metadata (`pace-eval`) & CLI entry points
```

---

## CLI & Python API Reference

Install `pace-eval` from PyPI:

```bash
pip install pace-eval
```

Size a token-equated single-agent baseline in three lines of Python (`PACE`, Sajjadi Mohammadabadi, 2026):

```python
import pace

plan = pace.plan_baseline(agents=3, rounds=2, prompt_tokens=400, msg_tokens=100)
print(plan.k_tok, plan.pool_credit, plan.pool_refute)  # 7.2, 8, 7
```

### From existing logs to an appendix card (v0.3.0)

```python
import pace

result = pace.compare("mas_runs.csv", "sas_samples.jsonl", baseline_category="C")  # paths, DataFrames or lists of dicts
result.to_latex("pace_card.tex")      # booktabs PACE Evaluation Card (fits one ICML/NeurIPS column)
print(result.methods_text())          # LaTeX paragraph: what was matched, the interval, the verdict, the scope
```

- `pace.audit(data)` normalizes a CSV, JSONL, DataFrame or list of dicts (`item_id`, a score, `prompt_tokens`, `completion_tokens`, `calls`, and optional `reasoning_tokens`, `cached_prompt_tokens`, `cost_usd`, `latency_s`, `independent_samples`, `tool_calls`, `verifier_calls`, `model_id`, `trial_id`). Missing values stay `None` and are reported as not recorded; they are never read as zero. Reasoning tokens are not counted twice when `completion_tokens` already include them.
- `pace.compare(mas, sas)` pairs the two logs on `item_id`, lists unpaired items (or rejects them with `on_unmatched="raise"`), averages repeated trials within an item, counts a re-logged SAS sample once, and checks the requested category: `C` is accepted only when the matched resource was measured on every paired item of both arms and agrees within the tolerance. Otherwise the call raises, or with `strict_category=False` the result is scoped as a retrospective accounting audit.
- `pace.plan_baseline(pace.audit("mas_trace.jsonl"))` sizes the pool from measured tokens; the original `compare(mas_answers, sas_samples, gold, k)` signature still works.
- Inspect AI: [`examples/inspect_parity/`](examples/inspect_parity/) compares two logs offline (synthetic fixtures; `.json` built in, native `.eval` with `pip install 'pace-eval[inspect]'`) and documents why Inspect's `mode` epoch reducer is not a plurality vote.
- LiteLLM: `litellm.callbacks = [pace.PaceLogger("trace.jsonl")]` plus `with pace.trace(item_id=..., agent=..., round=...)` logs every call, including calls without usage (null tokens); see [`pace/examples/langgraph_integration.py`](pace/examples/langgraph_integration.py).
- Case studies on public traces: [Wunderlich et al. MMLU-Pro runs](docs/blog/wunderlich-case-study.html), [MAST AG2 failure traces](docs/blog/mast-case-study.html), and [MAST AG2 interventions](docs/blog/mast-interventions-case-study.html) (scripts in [`examples/`](examples/), pinned and hash-checked).

Run an offline CSV/DataFrame comparison using [`examples/compare_existing_csv.py`](examples/compare_existing_csv.py), or use the CLI:

```bash
pace studio                    # launches the zero-dependency browser UI (PACE Studio)
pace classify --config sas.json
pace audit run_trace.jsonl
pace import-logs --format inspect --input eval_log.json --output trace.jsonl && pace audit trace.jsonl
pace report --pool pool.jsonl --logs run.jsonl --system debate --export-latex card.tex
pace dynamics debate_log.jsonl --null null.jsonl --json
pace inflate --samples pool.jsonl --k 1,3,5,9,16,24 --wrong-options auto   # beta-binomial sampling inflation (auto needs an answer label per row)
pace card run_trace.jsonl --latex --output pace-card.tex
```

Constructive planning, simulation, meta-analysis, frontier, and rebuttal commands:

```bash
pace pool-size --agents 5 --rounds 3 --prompt-tokens 100 --msg-tokens 20 --json
pace simulate --mode debate --items 100 --agents 5 --rounds 3 --out debate.jsonl
pace meta --contrasts data/baseline_tier_contrasts.csv --scale log_or --json
pace power --p-base .55 --delta .10 --n-items 40 --json
pace benchmark-gen --route clue_grid --out clues.jsonl
pace aggregate-open --input candidates.jsonl --metric token_jaccard --out centroids.jsonl
pace plot --kind phase --out phase.svg
pace hidden-profile --n 100 --out hp.jsonl
pace frontier --samples pool.jsonl --logs run.jsonl --out frontier.pdf
pace rebuttal --contrasts data/baseline_tier_contrasts.csv --export-markdown rebuttal.md
```

End-to-end examples, interactive Colab notebook, GitHub Action CI workflow, and community study-submission playbook live in:
- [`notebooks/audit_your_log.ipynb`](notebooks/audit_your_log.ipynb) and [`notebooks/cme_quickstart.ipynb`](notebooks/cme_quickstart.ipynb)
- [`pace/examples/openai_quickstart.py`](pace/examples/openai_quickstart.py), [`pace/examples/langgraph_integration.py`](pace/examples/langgraph_integration.py), and [`pace/examples/crewai_integration.py`](pace/examples/crewai_integration.py)
- [`.github/workflows/pace_audit_action.yml`](.github/workflows/pace_audit_action.yml)
- [`docs/index.html`](docs/index.html), [`docs/EVALUATION_PATTERNS.md`](docs/EVALUATION_PATTERNS.md), [`docs/COMMUNITY_AND_PR_PLAYBOOK.md`](docs/COMMUNITY_AND_PR_PLAYBOOK.md), and [`.github/ISSUE_TEMPLATE/add_study_contrast.yml`](.github/ISSUE_TEMPLATE/add_study_contrast.yml)
- Visual assets: [`docs/assets/pace_explainer.gif`](docs/assets/pace_explainer.gif), [`docs/assets/pace_cheatsheet.png`](docs/assets/pace_cheatsheet.png), and [`docs/assets/pace_cheatsheet.pdf`](docs/assets/pace_cheatsheet.pdf)

Legacy imports (`from cme ...` and `from mae_eval ...`) remain supported alongside `pace`.

---

## Reporting Standard: Evaluation Card & Progressive Levels

Every completed comparison should report:
1. **The seven-field PACE Evaluation Card:** Baseline rung (`A`–`D`), resource vector $\mathbf{R}$, token accounting (prompt, completion, cached vs. uncached tokens), MAS/SAS resource ratios, frontier gap with 95% paired bootstrap CI, evidence/route structure (`shared` vs. `split`, verifier availability, model heterogeneity), and per-item resource distribution and stopping rules.
2. **Three progressive reporting levels:**
<!-- README_SPEC:BEGIN -->

**Placebo condition (S7).** Each peer message is replaced by a sample from a different item, truncated or repeated to match the character length of the message it replaces; it is not token-matched (realized token ratios of S7: 0.978 against S4 on MMLU-Pro, prompt 0.906 and completion 1.130; 1.475 against S4v on Hidden Profile, prompt 1.389 and completion 1.674). The placebo is content-mismatched, not content-free.

**Reporting levels.**
- **`PACE-Minimum`:** Category B/C baseline (for example nested initial-round self-consistency voting), full token and call counts, and paired bootstrap accuracy intervals.
- **`PACE-Recommended`:** Equal-token self-consistency frontier curve, directional feasibility across all six dimensions of the resource vector, and placebo control or split-view checks.
- **`PACE-Extended`:** Per-item budget matching, cache-weighted billing accounting, adaptive stopping distributions, hybrid call-graph edge counts, and peer-influence transition dynamics.

**Release manifest.** 116 files listed in `RELEASE_MANIFEST.json` (mode: local-only-staging).

<!-- README_SPEC:END -->

---

## Verification & Local Workbench

Run the offline release check and CLI smoke test:

```bash
python scripts/verify_release_offline.py
pace --help
```

Serve the local PACE Workbench (`docs/workbench.html`):

```bash
python -m pace workbench --serve --no-browser
```

---

## Citation

```bibtex
@article{sajjadi2026more,
  title   = {PACE: More Agents, More Samples, or More Thinking? Untangling Coordination, Ensembling, and Test-Time Compute in Multi-Agent LLMs},
  author  = {Sajjadi Mohammadabadi, Seyed Mahmoud},
  journal = {arXiv preprint arXiv:2611.17610},
  year    = {2026},
  eprint  = {2611.17610},
  archivePrefix = {arXiv},
  primaryClass  = {cs.AI},
  doi     = {10.48550/arXiv.2611.17610},
  url     = {https://arxiv.org/abs/2611.17610},
  note    = {Replication repository at https://github.com/mahmoudsajjadi/pace}
}
```
