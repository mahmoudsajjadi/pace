"""Offline tests for examples/mast_case_study.py and examples/mast_interventions_case_study.py on SYNTHETIC files in the MAST layout."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))

import mast_case_study as mast  # noqa: E402
import mast_interventions_case_study as interventions  # noqa: E402

CONTINUE = mast.CONTINUE + " (If you get to the answer, put it in \\boxed{}.)"


def two_agent_trace(item: str, correct: bool, n_turns: int, continues: int = 0, labels: dict | None = None, other_as_string: bool = False) -> dict:
    trajectory = [{"role": "assistant", "name": "mathproxyagent", "content": ["Let's use Python to solve a math problem."]}]
    for k in range(n_turns):
        trajectory.append({"role": "user", "name": "assistant", "content": ["x" * 100]})
        if k < n_turns - 1:
            reply = CONTINUE if k < continues else "42"
            trajectory.append({"role": "assistant", "name": "mathproxyagent", "content": [reply]})
    other = {"correct": correct, "answer": "1", "given": "1", "perturbation_type": "synthetic"}
    return {"synthetic": True, "instance_id": item, "problem_statement": ["synthetic"], "trajectory": trajectory,
            "other_data": repr(other) if other_as_string else other,
            "note": {"text": [""], "options": {name: ("yes" if flag else "no") for name, flag in (labels or {}).items()}}}


def group_chat_trace(item: str, correct: bool) -> dict:
    trajectory = [
        {"role": "assistant", "name": "Agent_Verifier", "content": ["synthetic problem statement"]},
        {"role": "user", "name": "chat_manager", "content": ["Hello everyone. We have assembled a great team today to answer questions."]},
        {"role": "user", "name": "Agent_Problem_Solver", "content": ["y" * 50]},
        {"role": "user", "name": "Agent_Code_Executor", "content": ["```python\nprint(1)\n```"]},
        {"role": "assistant", "name": "Agent_Verifier", "content": ["exitcode: 0 (execution succeeded)Code output: 1"]},
        {"role": "assistant", "name": "Agent_Verifier", "content": ["z" * 30]},
    ]
    return {"synthetic": True, "instance_id": item, "trajectory": trajectory, "other_data": repr({"correct": correct}), "note": {}}


def test_two_agent_quantities():
    q = mast.trace_quantities(two_agent_trace("i1", True, n_turns=3, continues=2))
    assert q["model_messages"] == 3 and q["model_chars"] == 300 and q["continue_replies"] == 2
    opening = len("Let's use Python to solve a math problem.")
    # transcript before message 1: opening; before message 2: opening + 100 + reply; before message 3: + 100 + reply
    reply = len(CONTINUE)
    assert q["prior_transcript_chars"] == opening + (opening + 100 + reply) + (opening + 200 + 2 * reply)
    assert q["authors"] == ["assistant"] and q["correct"] is True


def test_group_chat_quantities_exclude_fixed_and_execution_messages():
    q = mast.trace_quantities(group_chat_trace("g1", False))
    assert q["model_messages"] == 3  # solver, executor (code), verifier verdict
    assert q["authors"] == ["Agent_Code_Executor", "Agent_Problem_Solver", "Agent_Verifier"]
    assert q["correct"] is False


def test_other_data_stored_as_python_repr():
    assert mast.trace_quantities(two_agent_trace("i1", False, 2, other_as_string=True))["correct"] is False


def test_git_blob_sha_matches_git():
    assert mast.git_blob_sha(b"hello\n") == "ce013625030ba8dba906f756967f9e9ca394464a"


def test_source_rejects_a_file_that_does_not_match_the_pinned_hash(tmp_path):
    (tmp_path / "cache" / "traces" / "AG2").mkdir(parents=True)
    (tmp_path / "cache" / "traces" / "AG2" / "a.json").write_bytes(b"tampered\n")
    (tmp_path / "cache" / "tree.json").write_text(json.dumps({"tree": [{"path": "traces/AG2/a.json", "type": "blob",
                                                                        "sha": mast.git_blob_sha(b"original\n")}]}), encoding="utf-8")
    source = mast.MastSource(None, tmp_path / "cache")
    with pytest.raises(ValueError, match="does not match the blob hash"):
        source.read("traces/AG2/a.json")


def _write(root: Path, rel: str, record: dict) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record), encoding="utf-8")


def test_failure_study_end_to_end_on_a_synthetic_checkout(tmp_path):
    src = tmp_path / "MAST"
    _write(src, "traces/AG2/a_human.json", two_agent_trace("a", True, 3, 2, {"No attempt to verify outcome": True}))
    _write(src, "traces/AG2/b_human.json", two_agent_trace("b", False, 2, 0, {"No attempt to verify outcome": False}))
    _write(src, "traces/AG2/c.json", two_agent_trace("c", False, 2))
    _write(src, "traces/AG2/experiments/ignored/x.json", two_agent_trace("x", True, 9))
    out = tmp_path / "out"
    proc = subprocess.run([sys.executable, str(ROOT / "examples" / "mast_case_study.py"), "--source-dir", str(src), "--out", str(out)],
                          capture_output=True, text=True, timeout=120, env=dict(os.environ, PYTHONPATH=str(ROOT)))
    assert proc.returncode == 0, proc.stderr
    report = json.loads((out / "mast_ag2_summary.json").read_text(encoding="utf-8"))
    assert report["source"]["files"] == 3 and report["source"]["files_with_human_suffix"] == 2
    assert report["accuracy"] == {"correct": 1, "incorrect": 2}
    assert report["overall"]["model_messages"]["mean"] == pytest.approx(7 / 3, abs=0.01)
    assert report["failure_modes_human_labelled"]["No attempt to verify outcome"]["traces_with_label"] == 1
    assert "not recorded (left missing, not set to zero)" in report["pace_audit_summary"]
    assert "calls" in report["pace_audit_summary"] and "2.33 per item" in report["pace_audit_summary"]


def test_intervention_study_on_a_synthetic_checkout(tmp_path):
    src = tmp_path / "MAST"
    items = ["p%d" % i for i in range(6)]
    for seed in interventions.SEEDS:
        for i, item in enumerate(items):
            base = "traces/AG2/experiments/trajs_gpt-4o_%s_%d/%s.json"
            _write(src, base % ("orig_prompt_orig_topology", seed, item), two_agent_trace(item, i < 3, 2))
            _write(src, base % ("impr_prompt_orig_topology", seed, item), two_agent_trace(item, i < 4, 3, 1))
            _write(src, base % ("impr_prompt_impr_topology", seed, item), group_chat_trace(item, i < 4))
    out = tmp_path / "out"
    assert interventions.main(["--source-dir", str(src), "--out", str(out)]) == 0
    report = json.loads((out / "mast_ag2_interventions_gpt-4o.json").read_text(encoding="utf-8"))
    assert report["shared_items"] == 6
    assert report["arms"]["baseline"]["accuracy_on_shared_items"] == 0.5
    assert report["arms"]["prompt"]["accuracy_on_shared_items"] == pytest.approx(4 / 6, abs=1e-4)
    c = report["contrasts"]["prompt_vs_baseline"]
    assert c["accuracy_gain"] == pytest.approx(1 / 6, abs=1e-4) and c["items_better"] == 1 and c["items_worse"] == 0
    assert c["resource_ratios"]["model_messages"] == pytest.approx(1.5)
    assert report["contrasts"]["topology_vs_prompt"]["resource_ratios"]["model_messages"] == pytest.approx(1.0)
    assert report["contrasts"]["topology_vs_prompt"]["resource_ratios"]["continue_replies"] == 0.0
