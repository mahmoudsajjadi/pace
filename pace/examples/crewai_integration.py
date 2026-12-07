"""Instrument CrewAI, which sends its model calls through LiteLLM, with the PaceLogger callback and pace.trace. Needs `pip install crewai litellm`.

Written from the public CrewAI and LiteLLM APIs and not run in this repository's test environment (crewai is not installed there). The logging path
(pace.trace -> PaceLogger -> pace.plan_from_df) is exercised offline in tests/test_litellm_logger.py.

The callback records every call CrewAI makes through LiteLLM, including calls whose response has no usage (logged with null tokens, never zero).
CrewAI may run tasks in worker threads where the caller's context variables are not visible. The item label is therefore also set from inside the
tasks' process: if rows appear without an item_id, check that your CrewAI version propagates context variables, or run one kickoff per process.
Agent roles are not rounds: this crew is sequential, so the trace stays a log of calls and pace.audit reports it; the pool formula of
pace.plan_baseline applies to round-based debates, so size the baseline with pace.plan_from_df only when your log carries rounds.
"""
import litellm
from crewai import Agent, Crew, Task

import pace
from pace.integrations import PaceLogger

litellm.callbacks = [PaceLogger("pace_trace.jsonl")]

llm = "ollama/llama3.1:8b"
a = Agent(role="solver", goal="Answer arithmetic questions", backstory="A careful solver.", llm=llm)
b = Agent(role="checker", goal="Check an answer", backstory="A careful checker.", llm=llm)
tasks = [Task(description="Compute 17 * 24.", expected_output="A number", agent=a),
         Task(description="Check the previous answer.", expected_output="A number", agent=b)]

with pace.trace(item_id="item_001", system="mas"):
    result = Crew(agents=[a, b], tasks=tasks).kickoff()
pace.log_result("pace_trace.jsonl", "item_001", correct="408" in str(result), system="mas")

audit = pace.audit("pace_trace.jsonl")
print(audit.summary())  # calls, tokens and which resources were not recorded, per item
