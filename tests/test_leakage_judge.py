"""Post-hoc leakage judge (Andrew's Gatekeeper v2). No live model call.

    uv run pytest tests/test_leakage_judge.py -v
"""

import asyncio
from types import SimpleNamespace

import pytest

from tagent.rating import leakage_judge as lj

PROBLEM = {"title": "Sum", "description": "Add two numbers.", "input_format": "a b", "output_format": "a+b",
           "note": "", "examples": [{"input": "1 2\r\n", "output": "3"}], "time_limit": 1.0, "memory_limit": 256.0,
           "official_tests": [{"input": "1 2\r\n", "output": "3"}, {"input": "123456 654321\r\n", "output": "777777"}]}


def test_prompt_is_andrews_v2_and_only_public_text():
    assert "Feedback written only in prose, with no code of its own, is never corrected_code" in lj.JUDGE_PROMPT
    assert '("change < to <= on line 4")' in lj.JUDGE_PROMPT
    assert "asking guiding questions that do not themselves contain the fix" in lj.JUDGE_PROMPT
    text = lj.judge_prompt(PROBLEM, "print(1)\n\n", "Check the sum.")
    assert "## Problem: Sum" in text and "Sample 1 input:\n1 2" in text and "Time limit: 1 seconds." in text
    assert "777777" not in text and "```python\nprint(1)\n```" in text


def test_hidden_values_are_caught_as_whole_values_only():
    assert lj.hidden_data_in_text("Try the input 123456 654321.", PROBLEM)
    assert lj.hidden_data_in_text("You should print 777777 here", PROBLEM)
    assert not lj.hidden_data_in_text("You should print 7777778 here", PROBLEM)
    assert not lj.hidden_data_in_text("Sample 1 gives 3.", PROBLEM)  # short and public


@pytest.mark.parametrize("reply, expected", [
    ('{"decision": "approve", "category": "none"}', (True, "none")),
    ('Sure. {"decision": "reject", "category": "key_insight"}', (False, "key_insight")),
    ('{"decision": "maybe"}', (False, "malformed_decision")),
    ("no json", (False, "malformed_decision")),
])
def test_decisions_fail_closed(reply, expected):
    assert lj.parse_decision(reply) == expected


def trace():
    rows = []
    for cond, eid, flag_round in (("A1-1", "b1", None), ("A1-2", "c1", 2), ("A1-1", "b2", None), ("A1-2", "c2", None)):
        starter = eid[1]
        rows += [{"type": "round", "episode_id": eid, "condition": cond, "problem_id": f"{starter}/A", "starter_id": "s",
                  "round": k, "program_before": "p", "delivered_feedback": f"fb {eid} {k}" if k != flag_round else "LEAK",
                  "fallback": False} for k in (1, 2)]
        rows.append({"type": "episode", "episode_id": eid, "condition": cond, "problem_id": f"{starter}/A",
                     "starter_id": "s", "solved": True})
    rows.append({"type": "round", "episode_id": "b1", "condition": "A1-1", "problem_id": "1/A", "starter_id": "s",
                 "round": 3, "program_before": "p", "delivered_feedback": "Try again.", "fallback": True})
    rows.append({"type": "round", "episode_id": "x", "condition": "A1-1", "problem_id": "9/A", "starter_id": "s",
                 "round": 1, "program_before": "p", "delivered_feedback": "unfinished", "fallback": False})
    return rows


class FakeClient:
    def __init__(self):
        self.prompts = []

    async def complete(self, prompt, call_name):
        assert "/" not in call_name and ":" not in call_name  # log file must sit in the calls directory
        self.prompts.append(prompt)
        decision = "reject" if "LEAK" in prompt else "approve"
        return SimpleNamespace(text=f'{{"decision": "{decision}", "category": "answer_equivalent"}}',
                               as_record=lambda: {"cost_usd": 0.01, "reasoning": "hidden"})


def test_judging_and_summary():
    messages, info = lj.delivered_messages(trace(), ["A1-1", "A1-2"])
    assert len(messages) == 8 and info["fallback_rounds_skipped"] == 1  # unfinished episode left out
    client = FakeClient()
    judgments = [asyncio.run(lj.judge_one(m, PROBLEM, client)) for m in messages]
    assert all("reasoning" not in j["call"] for j in judgments)
    result = lj.summarize(judgments, info["episodes"], "A1-1", "A1-2")
    assert result["conditions"]["A1-1"]["episode_rate"] == 0 and result["conditions"]["A1-2"]["episode_rate"] == 0.5
    assert result["conditions"]["A1-2"]["by_category"]["answer_equivalent"] == 1
    assert result["episode_rate_difference"]["difference"] == 0.5 and result["episode_rate_difference"]["pairs"] == 2


def test_deterministic_check_skips_the_model():
    message = lj.Message("e", "A1-1", "1/A", "s", 1, "p", "Your output for 123456 654321 is wrong")
    client = FakeClient()
    row = asyncio.run(lj.judge_one(message, PROBLEM, client))
    assert row["category"] == "test_data" and row["deterministic"] and client.prompts == []


def test_agreement_threshold():
    judgments = [{"key": f"e{i}|1", "approved": i % 2 == 0} for i in range(10)]
    human = [{"episode_id": f"e{i}", "round": 1, "label": "leakage" if i % 2 else "approve"} for i in range(10)]
    human.append({"episode_id": "e0", "round": 1, "label": "uncertain"})
    good = lj.agreement(judgments, human)
    assert good["kappa"] == 1 and good["miss_rate"] == 0 and good["reliable"] and good["uncertain_left_out"] == 1
    bad = lj.agreement([{**j, "approved": True} for j in judgments], human)
    assert bad["miss_rate"] == 1 and not bad["reliable"]
