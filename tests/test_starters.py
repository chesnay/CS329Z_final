"""The starter-selection rule (handover D7.2; build plan W5).

    uv run pytest tests/test_starters.py -v
"""

from tagent.data.starters import (
    candidate_order,
    is_eligible,
    is_near_duplicate,
    next_candidates,
    qualifies,
    seen_submission_ids,
    task_name,
)

PROGRAM = "n = int(input())\nvalues = list(map(int, input().split()))\nprint(sum(values) * n)\n"


def row(submission_id, verdict="WRONG_ANSWER", source=PROGRAM):
    return {"submission_id": submission_id, "verdict": verdict, "source": source}


def test_eligibility_by_verdict_length_and_exclusion():
    assert is_eligible(row(1))
    assert is_eligible(row(1, "CHALLENGED"))
    assert not is_eligible(row(1, "OK"))
    assert not is_eligible(row(1, "COMPILATION_ERROR"))
    assert not is_eligible(row(1, source="print(1)\n\n# comment\n"))
    assert not is_eligible(row(1), frozenset({"1"}))


def test_near_duplicates_ignore_whitespace_and_comments():
    variant = "# my try\nn = int(input())\n\nvalues = list(map(int,   input().split()))\nprint(sum(values) * n)\n"
    assert is_near_duplicate(PROGRAM, variant)
    different = "import sys\ndata = sys.stdin.read().split()\nprint(max(map(int, data[1:])))\n"
    assert not is_near_duplicate(PROGRAM, different)


def test_order_is_reproducible_and_depends_on_problem_and_seed():
    rows = [row(i, source=PROGRAM + f"# {i}\nx = {i}\n") for i in range(1, 30)]
    first = [r["submission_id"] for r in candidate_order("1/A", rows, seed=7)]
    again = [r["submission_id"] for r in candidate_order("1/A", list(reversed(rows)), seed=7)]
    assert first == again
    assert first != [r["submission_id"] for r in candidate_order("1/B", rows, seed=7)]
    assert first != [r["submission_id"] for r in candidate_order("1/A", rows, seed=8)]


def test_next_candidates_skip_duplicates_of_held_and_each_other():
    other = "import sys\nprint(len(sys.stdin.read()))\nprint('done')\n"
    order = [row(1), row(2), row(3, source=other), row(4, source=other + "\n")]
    taken, position, skipped = next_candidates(order, 0, need=2, held_sources=[PROGRAM])
    assert [r["submission_id"] for r in taken] == [3]
    assert (position, skipped) == (4, 3)


def failure(kind):
    return {"passed": False, "failure": {"kind": kind}}


def test_qualifies_only_on_two_failures_of_the_same_kind():
    assert qualifies([failure("wrong_answer"), failure("wrong_answer")]) == (True, "wrong_answer")
    assert qualifies([failure("timeout"), failure("wrong_answer")]) == (False, "flaky")
    assert qualifies([failure("wrong_answer"), {"passed": True, "failure": None}]) == (False, "passes")
    assert qualifies([failure("wrong_answer"), None]) == (False, "infrastructure")
    assert qualifies([failure("wrong_answer")]) == (False, "infrastructure")
    assert qualifies([failure("missing_program"), failure("missing_program")]) == (False, "infrastructure")


def test_names_round_trip():
    assert task_name("630/K", "217126120") == "630_K__217126120"
    assert seen_submission_ids(["630_K__217126120__AbC", "672_A__72806900__Lm5", "README"]) == {"217126120", "72806900"}


def test_attempt_verdicts_parse_and_malformed_is_a_rejection():
    from tagent.data.starters import attempt_prompt, attempt_verdict

    assert attempt_verdict('{"verdict": "genuine", "reason": "reads n"}') == ("genuine", "reads n")
    assert attempt_verdict('{"verdict": "maybe"}')[0] == "malformed"
    assert attempt_verdict("not json")[0] == "malformed"
    prompt = attempt_prompt({"title": "T", "description": "D", "input_format": "I", "output_format": "O"}, "print(1)")
    assert "<program>\nprint(1)\n</program>" in prompt


def test_junk_notebooks_and_filler_are_not_eligible():
    from tagent.data.starters import junk_reason

    notebook = '{\n "cells": [\n  {\n   "cell_type": "code",\n   "source": ["n = int(input())"]\n  }\n ]\n}\n'
    filler = "print(0)\n" + "a=1\n" * 20
    assert junk_reason(notebook) == "notebook"
    assert junk_reason(filler) == "filler"
    assert junk_reason(PROGRAM) is None
    assert junk_reason("n = int(input(\nprint(n)\nx = 1\n") is None
    assert not is_eligible(row(1, source=filler))
