"""Known-answer scientific conformance tests for PACE (Parity-Aware Compute Evaluation)."""

from __future__ import annotations

import math
import pytest

import pace
from pace.pool_sizer import compute_k_tok


def _make_rows(correct_flags: list[int], total_tokens: int = 1000, reasoning_tokens=None) -> list[dict]:
    rows = []
    for idx, flag in enumerate(correct_flags, start=1):
        row = {
            "item_id": f"q{idx}",
            "correct": bool(flag),
            "prompt_tokens": int(total_tokens * 0.7),
            "completion_tokens": int(total_tokens * 0.3),
        }
        if reasoning_tokens is not None:
            row["reasoning_tokens"] = reasoning_tokens
        rows.append(row)
    return rows


def test_conformance_identical_arms_zero_gap():
    rows = _make_rows([1, 0, 1, 1, 0, 1, 0, 1], total_tokens=1000)
    res = pace.compare(rows, rows, baseline_category="C", strict_category=True)
    assert res.delta == pytest.approx(0.0, abs=1e-12)
    assert res.ci[0] == pytest.approx(0.0, abs=1e-12)
    assert res.ci[1] == pytest.approx(0.0, abs=1e-12)


def test_conformance_stronger_baseline_negative_gap():
    mas = _make_rows([1, 0, 0, 1, 0, 0, 0, 1], total_tokens=1000)
    sas = _make_rows([1, 1, 1, 1, 0, 1, 0, 1], total_tokens=1000)
    res = pace.compare(mas, sas, baseline_category="C", strict_category=True)
    assert res.delta < 0.0


def test_conformance_genuine_gain_matched_budget_positive_gap():
    mas = _make_rows([1, 1, 1, 1, 1, 1, 0, 1], total_tokens=1000)
    sas = _make_rows([1, 0, 0, 1, 0, 1, 0, 1], total_tokens=1000)
    res = pace.compare(mas, sas, baseline_category="C", strict_category=True)
    assert res.delta > 0.0
    assert res.resource_matched is True


def test_conformance_exceeded_budget_rejected_under_strict_category():
    mas = _make_rows([1, 1, 1, 1, 1, 1], total_tokens=2000)
    sas = _make_rows([1, 0, 0, 1, 0, 0], total_tokens=1000)
    with pytest.raises(ValueError):
        pace.compare(mas, sas, baseline_category="C", strict_category=True)


def test_conformance_missing_reasoning_tokens_stay_unrecorded():
    rows = _make_rows([1, 0, 1, 1], total_tokens=1000, reasoning_tokens=None)
    audit = pace.audit(rows)
    assert audit.missing_resources["reasoning_tokens"]["status"] == "not recorded"
    assert audit.items["q1"]["reasoning_tokens"] is None


def test_conformance_four_agents_three_rounds_pool_size():
    res = compute_k_tok(k_agents=4, t_rounds=3, c0_prompt_tokens=400, l_message_tokens=100)
    assert res["k_tok"] == pytest.approx(16.8, rel=1e-6)
    assert math.ceil(res["k_tok"]) == 17
    assert math.floor(res["k_tok"]) == 16


def test_conformance_disjoint_items_reported():
    mas = _make_rows([1, 0, 1, 1], total_tokens=1000)
    sas = _make_rows([1, 0, 1], total_tokens=1000)
    res = pace.compare(mas, sas, strict_category=False)
    assert res.shared_items == 3
    assert "q4" in res.parameters["unmatched_mas_ids"]
