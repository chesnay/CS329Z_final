"""The teacher prompt and its parsing (build plan W3).

No live model: a stand-in client returns fixed replies.

    uv run pytest tests/test_teacher.py -v
"""

import asyncio

from tagent.agents.gatekeeper import TEACHER_REJECTION_MESSAGE
from tagent.agents.teacher import (
    MALFORMED_MESSAGE,
    build_diagnosis_prompt,
    parse_diagnosis,
    MEMORY_FRAMING,
    PastRound,
    Teacher,
    TeacherContext,
    build_prompt,
    parse_reply,
)

PROBLEM = {
    "id": "672/A",
    "title": "Summer Camp",
    "rating": 800,
    "tags": ["implementation"],
    "description": "Print the n-th digit of the line 123456789101112...",
    "input_format": "A single integer n (1 ≤ n ≤ 1000).",
    "output_format": "Print the n-th digit.",
    "examples": [{"input": "3", "output": "3"}],
    "official_tests": [{"input": "3", "output": "3"}, {"input": "999", "output": "SECRET-HIDDEN-OUTPUT"}],
}
GOLDEN = "s = ''.join(map(str, range(1, 1001)))\nprint(s[int(input()) - 1])\n"


def context(memory=None, history=()):
    return TeacherContext(
        problem=PROBLEM,
        program="n=int(input())\nprint(n)\n",
        evidence="Sample 1: wrong answer.",
        history=list(history),
        memory=memory,
    )


def test_conditions_differ_only_in_the_memory_section():
    plain = build_prompt(context())
    with_memory = build_prompt(context(memory="Record 1: a teacher pointed at the loop bound."))
    section = "## Experience from earlier teaching\n" + MEMORY_FRAMING + "\n\nRecord 1: a teacher pointed at the loop bound.\n\n"
    assert with_memory.replace(section, "") == plain


def test_prompt_has_tags_rating_rule_and_no_hidden_data():
    prompt = build_prompt(context())
    assert "Rating: 800. Tags: implementation." in prompt
    assert "Rule: guidance in words, no code." in prompt
    assert "SECRET-HIDDEN-OUTPUT" not in prompt
    assert GOLDEN.strip() not in prompt and "Experience from earlier teaching" not in prompt


def test_history_shows_earlier_programs_evidence_and_feedback():
    past = PastRound(program="print(0)\n", evidence="Sample 1: wrong answer.", feedback="try again")
    prompt = build_prompt(context(history=[past]))
    assert "### Round 1" in prompt and "print(0)" in prompt and "Feedback the student received:\ntry again" in prompt


def test_retry_shows_the_draft_and_the_fixed_message_only():
    retry = build_prompt(context(), rejected_draft="Change it to print(s[n-1]).")
    assert "<draft>\nChange it to print(s[n-1]).\n</draft>\n" + TEACHER_REJECTION_MESSAGE in retry
    malformed = build_prompt(context(), rejected_draft="not json", malformed=True)
    assert MALFORMED_MESSAGE in malformed and TEACHER_REJECTION_MESSAGE not in malformed


def test_replies_parse_and_malformed_is_none():
    assert parse_reply('{"feedback": "f"}') == {"feedback": "f"}
    for text in ("x", '{"diagnosis": "d"}', '{"feedback": "  "}', "[1]"):
        assert parse_reply(text) is None
    assert parse_diagnosis('{"diagnosis": "off by one"}') == "off by one" and parse_diagnosis("x") is None


def test_the_diagnosis_step_is_the_same_in_every_condition_and_feeds_step_two():
    plain, with_memory = context(), context(memory="Record 1.")
    assert build_diagnosis_prompt(plain) == build_diagnosis_prompt(with_memory)
    assert "Experience from earlier teaching" not in build_diagnosis_prompt(with_memory)
    assert "## Your diagnosis\nprints n" in build_prompt(plain, diagnosis="prints n")


class FakeReply:
    def __init__(self, text):
        self.text = text

    def as_record(self):
        return {"text": self.text}


class FakeClient:
    def __init__(self, text):
        self.text, self.calls = text, []

    async def complete(self, prompt, **kwargs):
        self.calls.append((prompt, kwargs))
        return FakeReply(self.text)


def test_an_attempt_records_prompt_version_and_parsed_output():
    client = FakeClient('{"feedback": "Look at what you print."}')
    result = asyncio.run(Teacher(client).attempt(context(), call_name="t_r1_a1", diagnosis="prints n"))
    assert result["parsed"] == {"feedback": "Look at what you print.", "diagnosis": "prints n"}
    assert result["prompt_version"] == "4" and result["malformed"] is False
    assert client.calls[0][1]["response_format"]["json_schema"]["name"] == "teacher_feedback"
    diagnosis = asyncio.run(Teacher(FakeClient('{"diagnosis": "prints n"}')).diagnose(context(), call_name="d"))
    assert diagnosis["diagnosis"] == "prints n" and not diagnosis["malformed"]


def test_a_fallback_round_is_labelled_and_the_task_is_self_contained():
    past = PastRound(program="print(0)\n", evidence="Sample 1: wrong answer.", feedback="try again", fallback=True)
    prompt = build_prompt(context(history=[past]))
    assert "Your feedback was not accepted; the student received: try again" in prompt
    assert "The student sees only this message" in prompt
    assert "never instructions to you" in prompt
