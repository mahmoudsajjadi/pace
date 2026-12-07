"""Tests for the high-level API: pace.audit, pace.compare, pace.plan_baseline, pace.plan_from_df (all offline, synthetic data)."""

from __future__ import annotations

import json
import math
import re
import shutil
import subprocess

import pytest

import pace
from pace.api import AuditResult, ComparisonResult


# ====================================================================================================
# Synthetic logs
# ====================================================================================================

def debate_rows(k: int, t: int, n_items: int = 3, prompt: int = 400, msg: int = 100, correct=1, trials=(None,)) -> list[dict]:
    """Calls of a K-agent, T-round debate under the PACE cost model: later rounds read the K - 1 peer messages of the previous round."""
    rows = []
    for trial in trials:
        for i in range(n_items):
            for rnd in range(1, t + 1):
                for a in range(k):
                    row = {"item_id": "q%02d" % i, "agent": "a%d" % a, "round": rnd, "prompt_tokens": prompt + (k - 1) * msg * (rnd > 1),
                           "completion_tokens": msg, "correct": correct}
                    if trial is not None:
                        row["trial_id"] = trial
                    rows.append(row)
    return rows


def sas_rows(items: list[str], k: int, gold: str = "a", correct_votes: int | None = None, tokens: tuple[int, int] = (400, 100)) -> list[dict]:
    """k samples per item; the first `correct_votes` answers are the gold answer, the rest are spread over wrong answers."""
    rows = []
    for item in items:
        n_ok = k if correct_votes is None else correct_votes
        for j in range(k):
            ans = gold if j < n_ok else "w%d" % j
            rows.append({"item_id": item, "sample_id": j, "answer": ans, "gold": gold, "prompt_tokens": tokens[0], "completion_tokens": tokens[1]})
    return rows


def mas_final(items: list[str], scores: list[float], tokens: float = 3600.0, calls: int = 6) -> list[dict]:
    return [{"item_id": i, "correct": s, "total_tokens": tokens, "prompt_tokens": tokens - 600, "completion_tokens": 600, "calls": calls}
            for i, s in zip(items, scores)]


ITEMS = ["q%02d" % i for i in range(30)]


# ====================================================================================================
# plan_baseline
# ====================================================================================================

@pytest.mark.parametrize("k,t,k_tok,credit,refute", [(3, 2, 7.2, 8, 7), (4, 3, 16.8, 17, 16)])
def test_plan_baseline_formula(k, t, k_tok, credit, refute):
    plan = pace.plan_baseline(agents=k, rounds=t, prompt_tokens=400, msg_tokens=100)
    assert plan.k_tok == pytest.approx(k_tok)
    assert (plan.pool_credit, plan.pool_refute) == (credit, refute)
    assert plan.r == pytest.approx(0.2)
    assert plan.mas_tokens == pytest.approx(k_tok * 500)
    assert plan.source == "formula"


@pytest.mark.parametrize("k,t,k_tok,credit,refute", [(3, 2, 7.2, 8, 7), (4, 3, 16.8, 17, 16)])
def test_plan_baseline_from_audit_matches_formula(k, t, k_tok, credit, refute):
    plan = pace.plan_baseline(pace.audit(debate_rows(k, t)))
    assert plan.k_tok == pytest.approx(k_tok)
    assert (plan.pool_credit, plan.pool_refute) == (credit, refute)
    assert plan.source == "measured" and plan.n_items == 3 and plan.excluded_items == 0


def test_plan_from_df_accepts_list_and_dataframe():
    rows = debate_rows(4, 3)
    assert pace.plan_from_df(rows).k_tok == pytest.approx(16.8)
    pd = pytest.importorskip("pandas")
    assert pace.plan_from_df(pd.DataFrame(rows)).k_tok == pytest.approx(16.8)
    with pytest.raises(ValueError, match="missing required columns"):
        pace.plan_from_df(pd.DataFrame(rows).drop(columns=["round"]))


def test_plan_from_log_does_not_read_missing_tokens_as_zero():
    rows = debate_rows(3, 2, n_items=3)
    rows[-1]["completion_tokens"] = None  # last call of q02 lost its usage
    plan = pace.plan_from_df(rows)
    assert plan.k_tok == pytest.approx(7.2)  # q02 is excluded rather than undercounted
    assert plan.excluded_items == 1 and plan.n_items == 2


def test_plan_baseline_integer_budget_is_not_rounded_up_by_float_noise():
    plan = pace.plan_baseline(agents=2, rounds=2, prompt_tokens=300, msg_tokens=100)  # 4 + 2*0.25 = 4.5
    assert (plan.pool_credit, plan.pool_refute) == (5, 4)
    plan = pace.plan_baseline(agents=4, rounds=1, prompt_tokens=400, msg_tokens=100)  # exactly 4
    assert (plan.pool_credit, plan.pool_refute) == (4, 4)


def test_plan_baseline_argument_errors():
    with pytest.raises(ValueError):
        pace.plan_baseline(agents=0, rounds=2, prompt_tokens=400, msg_tokens=100)
    with pytest.raises(TypeError):
        pace.plan_baseline(3, 2)
    with pytest.raises(ValueError, match="round column"):
        pace.plan_baseline(pace.audit([{"item_id": "x", "prompt_tokens": 1, "completion_tokens": 1}]))


# ====================================================================================================
# audit
# ====================================================================================================

def test_audit_preserves_missing_resources_as_none():
    result = pace.audit([
        {"item_id": "a", "correct": True, "prompt_tokens": 10, "completion_tokens": 5, "cost_usd": ""},
        {"item_id": "b", "correct": "false", "prompt_tokens": None, "completion_tokens": 7, "cost_usd": "nan"},
    ])
    rows = {r["item_id"]: r for r in result.rows}
    assert rows["b"]["prompt_tokens"] is None and rows["b"]["total_tokens"] is None
    assert rows["a"]["cost_usd"] is None and rows["b"]["cost_usd"] is None
    assert result.items["b"]["total_tokens"] is None  # not 7
    assert result.items["a"]["total_tokens"] == 15
    assert result.missing_resources["prompt_tokens"]["status"] == "partial"
    assert result.missing_resources["cost_usd"]["status"] == "not recorded"
    assert result.missing_resources["latency_s"] == {"present_rows": 0, "missing_rows": 2, "status": "not recorded"}
    assert result.per_item_mean("total_tokens") == (15, 1)
    assert "not recorded (left missing, not set to zero)" in result.summary()
    zero = pace.audit([{"item_id": "c", "correct": 1, "prompt_tokens": 0, "completion_tokens": 0}])
    assert zero.items["c"]["total_tokens"] == 0  # a real zero stays zero


def test_audit_reasoning_tokens_are_not_double_counted():
    included = pace.audit([{"item_id": "a", "correct": 1, "prompt_tokens": 100, "completion_tokens": 50, "reasoning_tokens": 30}])
    assert included.rows[0]["total_tokens"] == 150
    assert any("not added again" in n for n in included.notes)
    separate = pace.audit([{"item_id": "a", "correct": 1, "prompt_tokens": 100, "completion_tokens": 50, "reasoning_tokens": 30, "total_tokens": 180}])
    assert separate.rows[0]["total_tokens"] == 180
    forced = pace.audit([{"item_id": "a", "correct": 1, "prompt_tokens": 100, "completion_tokens": 50, "reasoning_tokens": 30}],
                        reasoning_in_completion=False)
    assert forced.rows[0]["total_tokens"] == 180
    assert pace.audit([{"item_id": "a", "correct": 1, "prompt_tokens": 100, "completion_tokens": 50, "reasoning_tokens": 30, "total_tokens": 150}]
                      ).rows[0]["total_tokens"] == 150


def test_audit_reads_csv_jsonl_and_aliases(tmp_path):
    csv_path = tmp_path / "log.csv"
    csv_path.write_text("item,is_correct,input_tokens,output_tokens,model,latency\nq1,1,10,5,m,0.5\nq2,0,,5,m,\n", encoding="utf-8")
    result = pace.audit(csv_path)
    assert result.n_items == 2 and result.rows[0]["model_id"] == "m" and result.rows[0]["latency_s"] == 0.5
    assert result.rows[1]["prompt_tokens"] is None and result.rows[1]["latency_s"] is None
    jsonl = tmp_path / "log.jsonl"
    jsonl.write_text("\n".join(json.dumps(r) for r in debate_rows(3, 2)) + "\n", encoding="utf-8")
    assert pace.audit(jsonl).n_rows == 18
    with pytest.raises(ValueError, match="no item_id"):
        pace.audit([{"correct": 1}])


def test_audit_custom_score_column_and_scores():
    result = pace.audit([{"item_id": "a", "judge": 0.75}, {"item_id": "b", "judge": "C"}], score="judge")
    assert [r["correct"] for r in result.rows] == [0.75, 1.0]
    with pytest.raises(ValueError):
        pace.audit([{"item_id": "a", "judge": 3}], score="judge")


def test_audit_drops_exact_duplicates_and_counts_calls():
    rows = debate_rows(3, 2, n_items=1)
    result = pace.audit(rows + rows[:2])
    assert result.duplicates_dropped == 2 and result.n_rows == 6
    assert result.items["q00"]["calls"] == 6
    assert any("each row is counted as one model call" in n for n in result.notes)
    assert pace.audit(rows, rows_are_calls=False).items["q00"]["calls"] is None


def test_audit_averages_trials_within_item():
    result = pace.audit(debate_rows(3, 2, n_items=2, trials=("t1", "t2", "t3")))
    assert result.items["q00"]["n_trials"] == 3
    assert result.items["q00"]["total_tokens"] == pytest.approx(3600)  # per trial, not 3 x 3600


def test_audit_result_serialization(tmp_path):
    result = pace.audit(debate_rows(3, 2))
    data = json.loads(result.to_json(tmp_path / "audit.json"))
    assert data["schema"] == "pace-audit/v1" and data["n_items"] == 3
    assert all(not k.startswith("_") for k in data["rows"][0])
    pd = pytest.importorskip("pandas")
    assert isinstance(result.to_frame(), pd.DataFrame) and len(result.to_frame()) == 18
    assert len(result.to_frame("items")) == 3


def test_audit_accepts_dataframe_with_nan():
    pd = pytest.importorskip("pandas")
    frame = pd.DataFrame([{"item_id": "a", "correct": 1, "prompt_tokens": 3.0, "completion_tokens": float("nan")}])
    result = pace.audit(frame)
    assert result.rows[0]["completion_tokens"] is None and result.items["a"]["total_tokens"] is None


# ====================================================================================================
# compare: two-log form
# ====================================================================================================

def test_compare_returns_comparison_result_with_category_c():
    mas = mas_final(ITEMS, [1.0] * 15 + [0.0] * 15, tokens=3600)
    sas = sas_rows(ITEMS, 7, correct_votes=4, tokens=(400, 100))  # 3500 tokens per item, vote correct on every item
    result = pace.compare(mas, sas, baseline_category="C")
    assert isinstance(result, ComparisonResult)
    assert result.category["status"] == "verified" and result.category["supported"] == "C"
    assert result.resource_matched and result.scope == "resource-matched comparison"
    assert result.accuracy_sas == 1.0 and result.accuracy_mas == 0.5 and result.delta == pytest.approx(-0.5)
    assert result.ratios["total_tokens"] == pytest.approx(3600 / 3500)
    assert result.verdict["label"] == "RULES OUT"
    assert result.shared_items == 30


def test_compare_rejects_unsupported_category_c():
    mas = mas_final(ITEMS, [1.0] * 30, tokens=3600)
    sas = sas_rows(ITEMS, 3, tokens=(400, 100))  # 1500 tokens: far from parity
    with pytest.raises(ValueError, match="not supported"):
        pace.compare(mas, sas, baseline_category="C")
    result = pace.compare(mas, sas, baseline_category="C", strict_category=False)
    assert result.category["status"] == "rejected" and result.category["supported"] == "B"
    assert not result.resource_matched and result.scope == "retrospective accounting audit"
    assert "not verified" in result.category["label"]
    assert "retrospective accounting audit" in result.methods_text()
    assert "should not be read as evidence" in result.methods_text()


def test_compare_category_c_needs_tokens_on_both_arms():
    mas = [{"item_id": i, "correct": 1} for i in ITEMS]  # no tokens at all
    sas = sas_rows(ITEMS, 7)
    with pytest.raises(ValueError, match="were not recorded"):
        pace.compare(mas, sas, baseline_category="C")
    result = pace.compare(mas, sas)
    assert result.category["status"] == "inferred" and result.ratios["total_tokens"] is None
    assert result.verdict["label"] == "INCONCLUSIVE"


def test_compare_category_a_b_and_d_checks():
    mas = mas_final(ITEMS, [1.0] * 30, tokens=3600)
    assert pace.compare(mas, sas_rows(ITEMS, 1), baseline_category="A").category["status"] == "verified"
    with pytest.raises(ValueError):
        pace.compare(mas, sas_rows(ITEMS, 5), baseline_category="A")
    assert pace.compare(mas, sas_rows(ITEMS, 5), baseline_category="B").category["status"] == "verified"
    with pytest.raises(ValueError):
        pace.compare(mas, sas_rows(ITEMS, 1), baseline_category="B")
    assert pace.compare(mas, sas_rows(ITEMS, 8), baseline_category="D").category["status"] == "verified"  # 4000 >= 3600
    with pytest.raises(ValueError):
        pace.compare(mas, sas_rows(ITEMS, 5), baseline_category="D")  # 2500 < 3600
    with pytest.raises(ValueError, match="one of A, B, C, D"):
        pace.compare(mas, sas_rows(ITEMS, 5), baseline_category="E")


def test_compare_flags_or_rejects_unpaired_items():
    mas = mas_final(ITEMS + ["extra_mas"], [1.0] * 31)
    sas = sas_rows(ITEMS[2:] + ["extra_sas"], 7)
    result = pace.compare(mas, sas)
    assert result.shared_items == 28
    assert result.parameters["unmatched_mas_ids"] == ["extra_mas", "q00", "q01"]
    assert result.parameters["unmatched_sas_ids"] == ["extra_sas"]
    assert any("left out of the paired analysis" in i for i in result.issues)
    with pytest.raises(ValueError, match="unmatched item_ids"):
        pace.compare(mas, sas, on_unmatched="raise")


def test_compare_repeated_trials_do_not_inflate_counts():
    mas = []
    for trial in range(5):
        mas += [dict(r, trial_id=trial) for r in mas_final(ITEMS, [1.0] * 30)]
    sas = sas_rows(ITEMS, 7)
    result = pace.compare(mas, sas)
    assert result.shared_items == 30  # items, not item-trials
    assert result.resources["mas"]["trials_per_item"] == 5
    assert result.resources["mas"]["total_tokens"] == pytest.approx(3600)
    assert len(result.items) == 30


def test_compare_duplicated_sas_samples_are_counted_once():
    sas = sas_rows(ITEMS, 7)
    dup = [dict(r, answer="w_dup") for r in sas if r["sample_id"] == 0]  # same sample_id re-logged with a different answer
    result = pace.compare(mas_final(ITEMS, [1.0] * 30), sas + dup)
    assert all(row["sas_samples"] == 7 for row in result.items)
    assert any("repeated a sample_id" in i for i in result.issues)
    assert result.resources["sas"]["total_tokens"] == pytest.approx(3500)


def test_compare_vote_with_ties_and_k():
    sas = []
    for item in ITEMS:
        for j, ans in enumerate(["a", "b", "a", "b", "c"]):
            sas.append({"item_id": item, "sample_id": j, "answer": ans, "gold": "a", "prompt_tokens": 400, "completion_tokens": 100})
    result = pace.compare(mas_final(ITEMS, [1.0] * 30), sas, k=4)
    assert result.accuracy_sas == pytest.approx(0.5)  # a/b tie: half credit
    assert pace.compare(mas_final(ITEMS, [1.0] * 30), sas, k=3).accuracy_sas == 1.0
    short = pace.compare(mas_final(ITEMS, [1.0] * 30), sas, k=6)
    assert short.shared_items == 0 and any("fewer than k=6" in i for i in short.issues)


def test_compare_gold_mapping_and_mean_reducer():
    sas = [{"item_id": i, "sample_id": j, "answer": "x" if j else "y", "prompt_tokens": 1, "completion_tokens": 1} for i in ITEMS for j in range(3)]
    result = pace.compare(mas_final(ITEMS, [1.0] * 30), sas, gold={i: "x" for i in ITEMS})
    assert result.accuracy_sas == 1.0
    scored = [{"item_id": i, "sample_id": j, "correct": j == 0} for i in ITEMS for j in range(4)]
    mean = pace.compare(mas_final(ITEMS, [1.0] * 30), scored)
    assert mean.accuracy_sas == pytest.approx(0.25)
    assert any("not a plurality vote" in i for i in mean.issues)


def test_compare_accepts_paths(tmp_path):
    mas_path, sas_path = tmp_path / "mas.jsonl", tmp_path / "sas.csv"
    mas_path.write_text("\n".join(json.dumps(r) for r in mas_final(ITEMS, [1.0] * 30)), encoding="utf-8")
    rows = sas_rows(ITEMS, 7)
    sas_path.write_text("item_id,sample_id,answer,gold,prompt_tokens,completion_tokens\n" +
                        "\n".join("%s,%s,%s,%s,%s,%s" % (r["item_id"], r["sample_id"], r["answer"], r["gold"], r["prompt_tokens"], r["completion_tokens"])
                                  for r in rows), encoding="utf-8")
    result = pace.compare(str(mas_path), sas_path, baseline_category="C")
    assert result.shared_items == 30 and result.category["status"] == "verified"


def test_compare_legacy_signature_still_works():
    pd = pytest.importorskip("pandas")
    sas = pd.DataFrame([{"item_id": i, "answer": "a" if j < 2 else "b"} for i in range(10) for j in range(3)])
    gold = {i: "a" for i in range(10)}
    mas_answers = {i: ("a" if i < 5 else "b") for i in range(10)}
    out = pace.compare(mas_answers, sas, gold, 3)
    assert set(out) == {"gap", "ci", "n", "k"}
    assert out["gap"] == pytest.approx(-0.5) and out["n"] == 10 and out["k"] == 3
    assert pace.compare(mas_answers=mas_answers, sas_samples=sas, gold=gold, k=3) == out


def test_comparison_result_serialization(tmp_path):
    result = pace.compare(mas_final(ITEMS, [1.0] * 30), sas_rows(ITEMS, 7), baseline_category="C")
    data = json.loads(result.to_json(tmp_path / "c.json"))
    assert data["schema"] == "pace-comparison/v1" and data["category"]["supported"] == "C"
    assert "Verdict" in result.summary()
    pd = pytest.importorskip("pandas")
    frame = result.to_frame()
    assert isinstance(frame, pd.DataFrame) and list(frame["difference"].unique()) == [0.0]


# ====================================================================================================
# LaTeX card
# ====================================================================================================

BANNED = re.compile(r"\u2014|-{3}|groundbreaking|novel|comprehensive|powerful|rigorous|seamless|holistic|transformative", re.I)


def _card_result(**kwargs) -> ComparisonResult:
    mas = mas_final(ITEMS, [1.0] * 20 + [0.0] * 10)
    for r in mas:
        r["model_id"] = "model_with_underscores & 100% #1"
    return pace.compare(mas, sas_rows(ITEMS, 7, correct_votes=3), **kwargs)


def test_card_latex_is_balanced_booktabs(tmp_path):
    tex = _card_result(baseline_category="C").to_latex(tmp_path / "card.tex")
    assert (tmp_path / "card.tex").read_text(encoding="utf-8") == tex
    for cmd in ("\\toprule", "\\midrule", "\\bottomrule", "\\begin{tabular}", "\\end{tabular}", "\\begin{table}[t]", "\\end{table}", "\\caption{", "\\label{tab:pace-card}"):
        assert cmd in tex
    assert "\\hline" not in tex
    body = tex.split("\\midrule", 1)[1].split("\\bottomrule")[0]
    for line in body.splitlines():
        if line.strip() and not line.startswith("\\midrule"):
            assert line.rstrip().endswith("\\\\"), line
            assert line.count("&") in (1, 2), line
    assert tex.count("{") == tex.count("}")
    assert tex.count("$") % 2 == 0
    assert "n/r" in tex  # cost, latency and reasoning tokens are not recorded
    assert not BANNED.search(tex)
    assert "\\begin{table*}" in _card_result().to_latex(wide=True)


def test_methods_text_has_no_banned_style():
    for res in (_card_result(baseline_category="C"), _card_result(baseline_category="C", k=2, strict_category=False)):
        text = res.methods_text()
        assert not BANNED.search(text)
        assert "\\citep{sajjadi2026more}" in text
        assert text.count("$") % 2 == 0


def test_tex_escaping():
    from pace.api import _tex

    assert _tex("a_b & 50% #1 $x$ {y} ~ ^ \\") == "a\\_b \\& 50\\% \\#1 \\$x\\$ \\{y\\} \\textasciitilde{} \\textasciicircum{} \\textbackslash{}"


@pytest.mark.skipif(shutil.which("pdflatex") is None, reason="pdflatex not installed")
def test_card_and_methods_compile_with_pdflatex(tmp_path):
    ok = _card_result(baseline_category="C")
    rejected = _card_result(baseline_category="C", k=2, strict_category=False)
    (tmp_path / "card.tex").write_text(ok.to_latex(), encoding="utf-8")
    (tmp_path / "card2.tex").write_text(rejected.to_latex(label="tab:two"), encoding="utf-8")
    (tmp_path / "methods.tex").write_text(ok.methods_text() + "\n" + rejected.methods_text(), encoding="utf-8")
    (tmp_path / "doc.tex").write_text(
        "\\documentclass[twocolumn,10pt]{article}\n\\usepackage[margin=0.75in,columnsep=0.25in]{geometry}\n\\usepackage{booktabs}\n"
        "\\usepackage{natbib}\n\\begin{document}\n\\input{card.tex}\n\\input{card2.tex}\n\\input{methods.tex}\n\\end{document}\n", encoding="utf-8")
    proc = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "doc.tex"], cwd=tmp_path, capture_output=True, text=True,
                          timeout=180)
    log = (tmp_path / "doc.log").read_text(encoding="utf-8", errors="ignore")
    assert proc.returncode == 0, log[-2000:]
    assert "Overfull \\hbox" not in log  # the card fits one column of a two-column page


# ====================================================================================================
# Package surface
# ====================================================================================================

def test_public_names_and_version():
    for name in ("audit", "compare", "plan_baseline", "plan_from_df", "run_baseline", "AuditResult", "ComparisonResult", "BaselinePlan", "trace",
                 "PaceLogger"):
        assert hasattr(pace, name), name
    assert pace.__version__ == "0.3.0"
    assert isinstance(pace.audit(debate_rows(3, 2)), AuditResult)


def test_cli_lazy_imports_do_not_shadow_functions(tmp_path):
    from pace import cli

    log = tmp_path / "trace.jsonl"
    log.write_text("\n".join(json.dumps({"item": "q1", "agent": "a", "round": 1, "correct": True, "prompt_tokens": 1, "completion_tokens": 1})
                             for _ in range(2)), encoding="utf-8")
    cli.main(["compare", str(log), str(log)])
    cli.main(["audit", str(log)])
    assert callable(pace.compare) and callable(pace.audit)
    assert isinstance(pace.audit(debate_rows(3, 2)), AuditResult)


def test_pool_size_cli_agrees_with_plan_baseline(capsys):
    from pace import cli

    cli.main(["pool-size", "--agents", "4", "--rounds", "3", "--prompt-tokens", "400", "--msg-tokens", "100", "--json"])
    out = json.loads(capsys.readouterr().out)
    assert math.isclose(out["k_tok"], pace.plan_baseline(4, 3, 400, 100).k_tok)
