# Extended Evaluation Patterns for PACE

This note collects five recurring resource-accounting patterns for applying Parity-Aware Compute Evaluation (PACE, [arXiv:2611.17610](https://arxiv.org/abs/2611.17610)) to verification, adaptive inference, LLM-as-judge pipelines, retrieval-grounded debate, and hardware-level latency reporting.

## 1. Separate Candidate Discovery From Selection and Adjudication
When a system uses a verifier, reasoning-tree auditor, or LLM judge to select among existing trajectories, report candidate-generation tokens and selection/adjudication tokens separately. Generating additional trajectories addresses solution discovery, whereas verification and branch-level auditing address correlated consensus among existing candidates. Under a matched total budget, include tree construction, verification, and final adjudication overhead when sizing the noncommunicating voting comparator (`pace pool-size`).

## 2. Hold Calibration Fixed in Adaptive-Budget Ablations
When evaluating an adaptive stopping or confidence-weighted policy at matched accuracy and coverage, fit calibration parameters and stopping thresholds on held-out data. Keep the confidence-estimation component fixed across ablations so policy gains are not confounded with differences in calibration.

## 3. Split Fixed Judge Budgets Using a Variance Pilot
When evaluating open-ended tasks with automated LLM judges under a fixed budget, estimate item-level variance and judge-level variance on a small pilot before scaling up. When the judge is consistent across runs but items vary widely in difficulty, allocating budget to additional test items yields narrower confidence intervals; when the judge is noisy on the same item, a small number of repeated judgments per item reduces evaluation noise before diminishing returns set in.

## 4. Match Retrieval, Evidence Access, and Judging in Self-Refine Controls
When comparing multi-agent debate against a single-agent self-refinement baseline at matched call counts and token budgets, also control retrieval budgets, external evidence access, and judging calls (`R_sys`). Isolating cross-agent message exchange requires holding external tool and retrieval affordances constant across both arms.

## 5. Preserve Hardware-Neutral Runtime Alongside Raw Token Counts
Because API prices change over time through subsidies and tier revisions, monetary cost alone is difficult to compare across months. Preserving estimated GPU runtime (separately for prefill and decode, accounting for memory transfer) alongside raw prompt and completion token counts allows independent readers to recompute cost for their own hardware or current API pricing (see [`examples/wunderlich_case_study.py`](../examples/wunderlich_case_study.py)).

---

- **Install:** `pip install pace-eval`
- **ICML / ICLR Rebuttal Kit:** https://mahmoudsajjadi.github.io/pace/rebuttal-kit/
- **Browser Workbench:** https://huggingface.co/spaces/sajjadi/pace-studio
