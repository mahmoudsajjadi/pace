"""Tests for pace.trace and pace.integrations.PaceLogger. Offline: no request leaves the machine and no API key is used."""

from __future__ import annotations

import asyncio
import datetime as dt
import importlib.util
import json
import os
import subprocess
import sys
import textwrap
import threading
from pathlib import Path
from types import SimpleNamespace

import pytest

import pace
from pace.integrations import PaceLogger, trace

ROOT = Path(__file__).resolve().parents[1]


def response(prompt=None, completion=None, reasoning=None, cached=None, model="m", usage=True):
    if not usage:
        return SimpleNamespace(model=model)
    details = SimpleNamespace(reasoning_tokens=reasoning) if reasoning is not None else None
    pdetails = SimpleNamespace(cached_tokens=cached) if cached is not None else None
    return SimpleNamespace(model=model, usage=SimpleNamespace(prompt_tokens=prompt, completion_tokens=completion,
                                                              completion_tokens_details=details, prompt_tokens_details=pdetails))


def rows(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


T0, T1 = dt.datetime(2026, 1, 1, 0, 0, 0), dt.datetime(2026, 1, 1, 0, 0, 2)


def test_success_event_records_tags_usage_and_latency(tmp_path):
    log = PaceLogger(tmp_path / "t.jsonl")
    with trace(item_id="q1", system="mas"):
        with trace(agent="a2", round=1):
            log.log_success_event({"model": "x", "response_cost": 0.002}, response(400, 100, reasoning=30, cached=50), T0, T1)
    (row,) = rows(tmp_path / "t.jsonl")
    assert row["item_id"] == "q1" and row["agent"] == "a2" and row["round"] == 1 and row["system"] == "mas"
    assert row["prompt_tokens"] == 400 and row["completion_tokens"] == 100
    assert row["reasoning_tokens"] == 30 and row["cached_prompt_tokens"] == 50
    assert row["latency_s"] == 2.0 and row["cost_usd"] == 0.002 and row["status"] == "success"


def test_missing_usage_is_logged_as_a_call_with_null_tokens(tmp_path):
    log = PaceLogger(tmp_path / "t.jsonl")
    with trace(item_id="q1", round=0):
        log.log_success_event({}, response(usage=False), None, None)
        log.log_success_event({}, SimpleNamespace(usage=SimpleNamespace()), None, None)  # usage object without counts
    first, second = rows(tmp_path / "t.jsonl")
    assert first["usage_missing"] is True and first["prompt_tokens"] is None and first["completion_tokens"] is None
    assert "usage_missing" not in second and second["prompt_tokens"] is None
    audit = pace.audit(tmp_path / "t.jsonl")
    assert audit.items["q1"]["calls"] == 2 and audit.items["q1"]["total_tokens"] is None  # never read as zero


def test_dict_usage_is_supported(tmp_path):
    log = PaceLogger(tmp_path / "t.jsonl")
    log.log_success_event({"model": "m"}, {"usage": {"prompt_tokens": 3, "completion_tokens": 4}}, None, None)
    (row,) = rows(tmp_path / "t.jsonl")
    assert (row["prompt_tokens"], row["completion_tokens"], row["model_id"]) == (3, 4, "m")


def test_nested_traces_merge_and_restore():
    assert trace.current() == {}
    with trace(item_id="q1", round=0):
        with trace(round=1, agent="a"):
            assert trace.current() == {"item_id": "q1", "round": 1, "agent": "a"}
        assert trace.current() == {"item_id": "q1", "round": 0}
        try:
            with trace(agent="b"):
                raise RuntimeError("boom")
        except RuntimeError:
            pass
        assert trace.current() == {"item_id": "q1", "round": 0}
    assert trace.current() == {}


def test_same_trace_object_can_be_reentered():
    t = trace(agent="a")
    with t:
        with t:
            assert trace.current() == {"agent": "a"}
        assert trace.current() == {"agent": "a"}
    assert trace.current() == {}


def test_trace_as_decorator_sync_and_async():
    @trace(agent="dec")
    def f():
        return trace.current()

    @trace(agent="adec")
    async def g():
        await asyncio.sleep(0)
        return trace.current()

    assert f() == {"agent": "dec"}
    assert asyncio.run(g()) == {"agent": "adec"}
    assert trace.current() == {}


def test_async_events_keep_their_own_context(tmp_path):
    log = PaceLogger(tmp_path / "t.jsonl")

    async def call(i):
        async with trace(item_id="q%d" % i, round=i):
            await asyncio.sleep(0.01 * (3 - i))
            await log.async_log_success_event({}, response(10, i), None, None)

    async def main():
        await asyncio.gather(*(call(i) for i in range(3)))

    asyncio.run(main())
    got = sorted((r["item_id"], r["round"], r["completion_tokens"]) for r in rows(tmp_path / "t.jsonl"))
    assert got == [("q0", 0, 0), ("q1", 1, 1), ("q2", 2, 2)]


def test_tags_captured_before_the_call_reach_a_worker_thread(tmp_path):
    log = PaceLogger(tmp_path / "t.jsonl")
    with trace(item_id="q9", agent="a1", round=2):
        log.log_pre_api_call("m", [], {"litellm_call_id": "c1"})
    worker = threading.Thread(target=log.log_success_event, args=({"litellm_call_id": "c1"}, response(1, 1), None, None))
    worker.start()
    worker.join()
    (row,) = rows(tmp_path / "t.jsonl")
    assert (row["item_id"], row["agent"], row["round"]) == ("q9", "a1", 2)
    assert log._pending == {}


def test_explicit_metadata_wins(tmp_path):
    log = PaceLogger(tmp_path / "t.jsonl")
    meta = trace(item_id="q5", agent="m").metadata({"other": 1})
    assert meta == {"other": 1, "pace": {"item_id": "q5", "agent": "m"}}
    with trace(item_id="ignored"):
        log.log_success_event({"litellm_params": {"metadata": meta}}, response(1, 1), None, None)
    (row,) = rows(tmp_path / "t.jsonl")
    assert row["item_id"] == "q5" and row["agent"] == "m"


def test_failure_event_is_recorded(tmp_path):
    log = PaceLogger(tmp_path / "t.jsonl")
    with trace(item_id="q1"):
        log.log_failure_event({"exception": ValueError("rate limited")}, None, None, None)
    (row,) = rows(tmp_path / "t.jsonl")
    assert row["status"] == "failure" and row["usage_missing"] is True and "rate limited" in row["error"]


def test_concurrent_writes_produce_valid_jsonl(tmp_path):
    log = PaceLogger(tmp_path / "t.jsonl")

    def work(i):
        for j in range(50):
            log.log_success_event({"metadata": {"pace": {"item_id": "q%d" % i, "round": j}}}, response(5, 5), None, None)

    threads = [threading.Thread(target=work, args=(i,)) for i in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert len(rows(tmp_path / "t.jsonl")) == 400


def test_logger_output_feeds_plan_from_df(tmp_path):
    """A 3-agent, 2-round debate logged through PaceLogger (fake responses) gives k_tok = 7.2, as plan_baseline does."""
    log = PaceLogger(tmp_path / "t.jsonl")
    for item in ("q1", "q2"):
        with trace(item_id=item, system="mas"):
            for rnd in (1, 2):
                for agent in ("a1", "a2", "a3"):
                    with trace(agent=agent, round=rnd):
                        log.log_success_event({}, response(400 + 200 * (rnd > 1), 100), None, None)
    plan = pace.plan_from_df(tmp_path / "t.jsonl")
    assert plan.k_tok == pytest.approx(7.2) and (plan.pool_credit, plan.pool_refute) == (8, 7)


def test_final_answer_rows_set_the_score_and_are_not_calls(tmp_path):
    """pace.log_result appends a score-only row; it must not count as a call nor make the item's tokens look missing."""
    log = PaceLogger(tmp_path / "t.jsonl")
    with trace(item_id="q1", system="mas"):
        for rnd in (1, 2):
            for agent in ("a1", "a2", "a3"):
                with trace(agent=agent, round=rnd):
                    log.log_success_event({}, response(400 + 200 * (rnd > 1), 100), None, None)
    pace.log_result(str(tmp_path / "t.jsonl"), "q1", correct=True, system="mas")
    audit = pace.audit(tmp_path / "t.jsonl")
    assert audit.items["q1"]["calls"] == 6 and audit.items["q1"]["total_tokens"] == 3600 and audit.items["q1"]["score"] == 1.0
    assert any("final-answer rows" in n for n in audit.notes)
    assert pace.plan_from_df(tmp_path / "t.jsonl").k_tok == pytest.approx(7.2)


def test_import_without_litellm(tmp_path):
    code = textwrap.dedent("""
        import sys
        sys.modules["litellm"] = None  # makes `import litellm` raise ImportError
        import pace
        from pace.integrations import PaceLogger
        assert PaceLogger.__mro__[1] is object, PaceLogger.__mro__
        print("ok")
    """)
    out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, timeout=120)
    assert out.returncode == 0, out.stderr
    assert "litellm" not in sys.modules or sys.modules.get("litellm") is not None  # this process is unaffected


@pytest.mark.skipif(importlib.util.find_spec("litellm") is None, reason="litellm not installed")
def test_real_litellm_mock_completions(tmp_path):
    """End to end with litellm's mock_response: sync, async and threaded calls; no network (api_base points at a closed local port)."""
    code = textwrap.dedent("""
        import asyncio, sys, time
        from concurrent.futures import ThreadPoolExecutor
        import litellm, pace
        from pace.integrations import PaceLogger
        path = sys.argv[1]
        litellm.callbacks = [PaceLogger(path)]
        offline = dict(api_base="http://127.0.0.1:9", api_key="offline-test", model="gpt-4o-mini", messages=[{"role": "user", "content": "q"}])
        with pace.trace(item_id="s1", system="mas"):
            with pace.trace(agent="a1", round=1):
                litellm.completion(mock_response="sync answer", **offline)
        async def one(i):
            async with pace.trace(item_id="as%d" % i, agent="a%d" % i, round=2):
                await litellm.acompletion(mock_response="async answer %d" % i, **offline)
        async def main():
            await asyncio.gather(*(one(i) for i in range(3)))
            await asyncio.sleep(1.0)  # let litellm's async logging tasks finish before the loop closes
        asyncio.run(main())
        def threaded(i):
            litellm.completion(mock_response="thread answer", metadata=pace.trace(item_id="th%d" % i, round=0).metadata(), **offline)
        with ThreadPoolExecutor(3) as ex:
            list(ex.map(threaded, range(3)))
        time.sleep(2.0)  # synchronous success callbacks may run on a litellm worker thread
    """)
    path = tmp_path / "trace.jsonl"
    env = dict(os.environ, LITELLM_LOCAL_MODEL_COST_MAP="True", OPENAI_API_KEY="", PYTHONPATH=str(ROOT))
    out = subprocess.run([sys.executable, "-c", code, str(path)], cwd=tmp_path, capture_output=True, text=True, timeout=300, env=env)
    assert out.returncode == 0, out.stderr[-3000:]
    got = rows(path)
    assert sorted(r["item_id"] for r in got) == ["as0", "as1", "as2", "s1", "th0", "th1", "th2"]  # each call exactly once
    s1 = next(r for r in got if r["item_id"] == "s1")
    assert s1["agent"] == "a1" and s1["round"] == 1 and s1["system"] == "mas"
    assert all(r["prompt_tokens"] is not None and r["completion_tokens"] is not None for r in got)
    assert all(r["round"] == 2 for r in got if r["item_id"].startswith("as"))
