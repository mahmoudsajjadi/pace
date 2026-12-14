# PACE Hidden Profile Control — Inspect Evals Register Package

This standalone Inspect AI `@task` module packages the **PACE Hidden Profile Control** benchmark (500 partitioned-evidence multiple-choice items with placebo controls) for registration in the UK AI Security Institute's [Inspect Evals Register](https://github.com/UKGovernmentBEIS/inspect_evals/blob/main/EVAL_REGISTER.md).

## Quick Run (Inspect AI)
```bash
pip install inspect-ai pace-eval datasets
inspect eval integrations/inspect_evals_hidden_profile/hidden_profile_task.py@pace_hidden_profile_control --model openai/gpt-4o-mini --limit 20
```

## Audit Resource Parity with PACE
```bash
pace import-logs --format inspect --input logs/*.eval --output run.jsonl
pace audit run.jsonl
```

## Proposed `EVAL_REGISTER.md` Entry (for PR to `UKGovernmentBEIS/inspect_evals`)
```markdown
| **PACE Hidden Profile Control** | Multi-agent partitioned-evidence reasoning and placebo-control benchmark (500 items) with six-dimensional resource-parity auditing | [mahmoudsajjadi/pace](https://github.com/mahmoudsajjadi/pace/tree/main/integrations/inspect_evals_hidden_profile) | [arXiv:2611.17610](https://arxiv.org/abs/2611.17610) |
```

## Steps to Register
1. Push this directory to `mahmoudsajjadi/pace` (`git push`).
2. Fork `UKGovernmentBEIS/inspect_evals`, add the row above to `EVAL_REGISTER.md`, and open a PR referencing your already-merged Inspect AI integration (`UKGovernmentBEIS/inspect_ai#7116`).
