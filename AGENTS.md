# Repository Guide for Automated Tools and Contributors (`pace-eval`)

## Project Identity
- **Name:** PACE (Parity-Aware Compute Evaluation)
- **Package:** `pace-eval` (v0.3.1, Python 3.10+, Apache-2.0)
- **Paper:** *PACE: More Agents, More Samples, or More Thinking? Untangling Coordination, Ensembling, and Test-Time Compute in Multi-Agent LLMs* (`arXiv:2611.17610`, v2, DOI `10.48550/arXiv.2611.17610`)
- **Canonical Website:** https://mahmoudsajjadi.github.io/pace/
- **Status:** Proposed evaluation protocol (preprint under peer review). Do not describe PACE as a mandatory standard or certified benchmark.

## Core Commands (Offline, No API Key Required)
```bash
pip install pace-eval==0.3.1
pace demo --out pace-demo
pace doctor
pace pool-size --agents 4 --rounds 3 --prompt-tokens 400 --msg-tokens 100
pace compare-logs --target target.csv --reference reference.csv --category C --axis tokens --reducer vote --reasoning included --tol 0.0 --dry-run
pace import-logs --format inspect --input eval_log.json --output trace.jsonl
```

## Core Python API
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
result.to_json("pace_report.json")
```

## Non-Negotiable Scientific Invariants
1. **Missing resources are `None` (`null`), never `0`.** Never substitute zero for unrecorded reasoning tokens, cost, latency, or tool calls.
2. **Independent trajectories (`R_sample`) are distinct from total model calls.** Four agents over three rounds make 12 calls but start from 4 independent trajectories.
3. **Preserve scope boundaries.** A token-matched pairwise comparison (`pace.compare`) does not establish superiority over an entire noncommunicating frontier or causal proof of coordination benefit.
4. **Never silently downgrade Category C.** When `strict_category=True`, a comparison that exceeds the declared matching tolerance must raise `ValueError`.
5. **Preserve arXiv v2 numbers and limitations.** Canonical verified statistics live in `data/evidence_registry.json` and `project-metadata.json`.

## Local Validation Commands
```bash
python -m pytest -q
python -m unittest discover -s tools/standardization -p test_toolkit.py
python scripts/pace_discovery.py audit
python scripts/check_seo.py
node tests/test_explore.cjs
node tests/test_browser.cjs
```
