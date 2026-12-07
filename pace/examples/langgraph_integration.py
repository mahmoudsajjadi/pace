"""Instrument a LangGraph debate with pace.trace and the LiteLLM PaceLogger, then size the token-matched baseline. Needs `pip install langgraph litellm`.

Written from the public LangGraph and LiteLLM APIs and not run in this repository's test environment (langgraph is not installed there). The
logging path itself (pace.trace -> PaceLogger -> pace.plan_from_df) is exercised offline in tests/test_litellm_logger.py.

Each node calls litellm inside `pace.trace(agent=..., round=...)`; the outer `pace.trace(item_id=...)` labels every call of one graph run. LangGraph
runs synchronous nodes in worker threads, so the node also passes the tags explicitly with `metadata=tags.metadata()`, which reaches the logger
on any thread. Without litellm, `pace.wrap(OpenAI(...))` plus `pace.track(...)` logs the same fields (see pace/examples/openai_quickstart.py).
"""
from typing import TypedDict

import litellm
from langgraph.graph import END, START, StateGraph

import pace
from pace.integrations import PaceLogger

litellm.callbacks = [PaceLogger("pace_trace.jsonl")]
MODEL = "ollama/llama3.1:8b"  # any litellm model string; a local Ollama model keeps the example at zero cost


class State(TypedDict):
    question: str
    notes: list


def agent(name: str, rnd: int):
    def node(state: State) -> dict:
        tags = pace.trace(agent=name, round=rnd)
        with tags:
            r = litellm.completion(model=MODEL, metadata=tags.metadata(),
                                   messages=[{"role": "user", "content": state["question"] + "\nPeer notes: " + str(state["notes"])}])
        return {"notes": state["notes"] + [r.choices[0].message.content]}
    return node


# Two agents, two rounds: a1 and a2 answer independently in round 1, then each revises after reading the other in round 2.
g = StateGraph(State)
for name in ("a1", "a2"):
    g.add_node(name + "_r1", agent(name, 1))
    g.add_node(name + "_r2", agent(name, 2))
g.add_edge(START, "a1_r1"); g.add_edge(START, "a2_r1")
g.add_edge("a1_r1", "a1_r2"); g.add_edge("a2_r1", "a1_r2")
g.add_edge("a1_r1", "a2_r2"); g.add_edge("a2_r1", "a2_r2")
g.add_edge("a1_r2", END); g.add_edge("a2_r2", END)
graph = g.compile()

for item_id, question in [("item_001", "What is 17 * 24?"), ("item_002", "What is 19 * 21?")]:
    with pace.trace(item_id=item_id, system="mas"):
        graph.invoke({"question": question, "notes": []})

# Token-matched pool sizes measured from the trace (k_tok = mean tokens per item / mean tokens of one first-round call).
plan = pace.plan_from_df("pace_trace.jsonl")
print("k_tok=%.2f  credit pool=%d  refute pool=%d" % (plan.k_tok, plan.pool_credit, plan.pool_refute))
print(pace.audit("pace_trace.jsonl").summary())
