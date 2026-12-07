"""Tests for Inspect AI ingestion (.json and .eval) and the offline examples/inspect_parity workflow."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import types
from collections import Counter
from pathlib import Path

import pytest

import pace
from pace.importers import INSPECT_EXTRA_HINT, inspect_rows, load_and_import, read_inspect_log

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "inspect_parity"


def test_fixtures_are_labelled_synthetic():
    for name in ("mas_log.json", "sas_log.json"):
        log = json.loads((EXAMPLE / name).read_text(encoding="utf-8"))
        assert log["synthetic"] is True and log["eval"]["metadata"]["synthetic"] is True
        assert log["eval"]["model"].startswith("synthetic/")
    assert "SYNTHETIC" in (EXAMPLE / "README.md").read_text(encoding="utf-8")


def test_inspect_rows_reads_scores_answers_usage_and_events():
    mas = inspect_rows(EXAMPLE / "mas_log.json")
    assert len(mas) == 40 and all(r["trial_id"] == "1" for r in mas)
    first = mas[0]
    assert first["prompt_tokens"] == 3000 and first["completion_tokens"] == 600 and first["total_tokens"] == 3600
    assert first["calls"] == 6 and first["correct"] in (0.0, 1.0) and first["answer"] in "ABCD"
    sas = inspect_rows(EXAMPLE / "sas_log.json", epochs_as="samples")
    assert len(sas) == 280 and Counter(r["item_id"] for r in sas)["q00"] == 7
    assert {r["sample_id"] for r in sas} == {str(i) for i in range(1, 8)}
    with pytest.raises(ValueError):
        inspect_rows(EXAMPLE / "sas_log.json", epochs_as="epochs")


def test_inspect_missing_usage_and_unscored_samples_stay_none():
    log = {"version": 2, "eval": {"model": "m"}, "samples": [
        {"id": 1, "epoch": 1, "target": "A", "scores": {}},
        {"id": 2, "epoch": 1, "target": ["B"], "scores": {"s": {"value": "P", "answer": "B"}}, "model_usage": {"m": {"input_tokens": 0, "output_tokens": 0}}},
    ]}
    a, b = inspect_rows(log)
    assert a["correct"] is None and a["prompt_tokens"] is None and a["calls"] is None
    assert b["correct"] == 0.5 and b["gold"] == "B" and b["prompt_tokens"] == 0.0  # a reported zero stays zero
    with pytest.raises(ValueError, match="scorer 'x' not found"):
        inspect_rows(log, scorer="x")


def test_audit_detects_inspect_json(tmp_path):
    result = pace.audit(EXAMPLE / "mas_log.json")
    assert result.n_items == 40 and result.items["q00"]["total_tokens"] == 3600


def test_epoch_mode_reducer_differs_from_plurality_vote():
    """Inspect's `mode` over binary scores is not a plurality vote over answers (README caveat): item q00 of the SAS fixture."""
    rows = [r for r in inspect_rows(EXAMPLE / "sas_log.json", epochs_as="samples") if r["item_id"] == "q00"]
    gold = rows[0]["gold"]
    vote = Counter(r["answer"] for r in rows).most_common(1)[0][0]
    mode_of_scores = Counter(r["correct"] for r in rows).most_common(1)[0][0]
    assert vote == gold and mode_of_scores == 0.0
    result = pace.compare(EXAMPLE / "mas_log.json", pace.audit(inspect_rows(EXAMPLE / "sas_log.json", epochs_as="samples")))
    q00 = next(r for r in result.items if r["item_id"] == "q00")
    assert q00["sas_score"] == 1.0  # PACE votes over extracted answers


def test_eval_without_inspect_ai_gives_install_hint(tmp_path, monkeypatch):
    monkeypatch.setitem(sys.modules, "inspect_ai", None)
    monkeypatch.setitem(sys.modules, "inspect_ai.log", None)
    fake = tmp_path / "run.eval"
    fake.write_bytes(b"PK\x03\x04")
    with pytest.raises(ImportError) as err:
        read_inspect_log(fake)
    assert "pace-eval[inspect]" in str(err.value) and str(err.value) == INSPECT_EXTRA_HINT
    with pytest.raises(ImportError):
        pace.audit(fake)


def test_eval_is_read_through_inspect_reader(tmp_path, monkeypatch):
    payload = json.loads((EXAMPLE / "mas_log.json").read_text(encoding="utf-8"))

    class FakeLog:
        def model_dump(self, mode="python", exclude_none=False):
            assert mode == "json"
            return payload

    calls = []
    log_module = types.ModuleType("inspect_ai.log")
    log_module.read_eval_log = lambda path: calls.append(path) or FakeLog()
    package = types.ModuleType("inspect_ai")
    package.log = log_module
    monkeypatch.setitem(sys.modules, "inspect_ai", package)
    monkeypatch.setitem(sys.modules, "inspect_ai.log", log_module)
    path = tmp_path / "run.eval"
    path.write_bytes(b"PK")
    assert len(inspect_rows(path)) == 40 and calls == [str(path)]
    assert pace.audit(path).n_items == 40
    assert len(load_and_import(str(path), "inspect")) > 0


def test_inspect_parity_example_runs_offline(tmp_path):
    env = {k: v for k, v in os.environ.items() if not k.endswith("_API_KEY")}
    env["PYTHONPATH"] = str(ROOT)
    out = subprocess.run([sys.executable, str(EXAMPLE / "analyze.py"), "--out", str(tmp_path)], capture_output=True, text=True, timeout=120,
                         env=env, cwd=tmp_path)
    assert out.returncode == 0, out.stdout + out.stderr
    assert "card matches expected_card.tex" in out.stdout
    assert "Baseline category: C (verified)" in out.stdout
    assert "mode of the binary scores" in out.stdout
    for name in ("card.tex", "methods.tex", "comparison.json"):
        assert (tmp_path / name).exists()
    assert (tmp_path / "card.tex").read_text(encoding="utf-8") == (EXAMPLE / "expected_card.tex").read_text(encoding="utf-8").replace("\r\n", "\n")


def test_fixture_generator_is_deterministic(tmp_path):
    before = {n: (EXAMPLE / n).read_bytes() for n in ("mas_log.json", "sas_log.json")}
    out = subprocess.run([sys.executable, str(EXAMPLE / "make_fixtures.py")], capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stderr
    for name, data in before.items():
        assert (EXAMPLE / name).read_bytes().replace(b"\r\n", b"\n") == data.replace(b"\r\n", b"\n")
