"""cme: measure a multi-agent system against the self-consistency frontier at its measured token cost.

Commands: `pace proxy` (logging proxy), `pace baseline` (greedy + sample pool), `pace report` (frontier gap, resource card, table, figure).
Built on mae_eval (resource vector and parity auditor). Python API: pace.frontier_gap, pace.build_report, pace.resource_card, pace.wrap (log a client's usage without a proxy), pace.track (label items and rounds), pace.Session (framework-neutral call accounting; null for missing usage, critical path versus summed latency),
pace.audit / pace.compare / pace.plan_baseline (publication workflow: normalize logs, pair MAS and SAS, write a booktabs card), pace.trace and pace.PaceLogger (LiteLLM).
"""
from .frontier import Pool, frontier_at, frontier_curve, frontier_gap, pav_increasing
from .report import build_report, to_latex
from .client import wrap, track, log_result
from .sdk import Session
from .api import AuditResult, BaselinePlan, ComparisonResult, audit, compare, plan_baseline, plan_from_df, run_baseline
from .integrations.litellm_logger import PaceLogger, trace

__version__ = "0.3.0"
__all__ = [
    "Pool",
    "frontier_at",
    "frontier_curve",
    "frontier_gap",
    "pav_increasing",
    "build_report",
    "to_latex",
    "wrap",
    "track",
    "log_result",
    "Session",
    "AuditResult",
    "BaselinePlan",
    "ComparisonResult",
    "PaceLogger",
    "audit",
    "plan_baseline",
    "plan_from_df",
    "run_baseline",
    "compare",
    "trace",
]
