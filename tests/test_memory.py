"""Memory: records, lessons, BM25 retrieval, placebo, snapshots (build plan W8).

No live model: lesson distillation is tested through ``validate``.

    uv run pytest tests/test_memory.py -v
"""

import json
import math
import os

import pytest

from tagent.memory.lessons import FALLBACK, Lesson, group_records, validate
from tagent.memory.records import Record, build_records, pools
from tagent.memory.retrieval import BM25, K, placebo, render_memory, retrieve_records, select_lessons
from tagent.memory.snapshot import MemoryProvider, load_snapshot, write_snapshot


def rec(rid, problem, kind="wrong_answer", outcome="passed", tags=("math",), program="print(1)", diagnosis="d"):
    return Record(rid, f"e-{rid}", problem, "s", 1, f"T{problem}", tuple(tags), 1000, kind, "E", diagnosis,
                  f"feedback {rid}", outcome, None if outcome == "passed" else "wrong_answer on hidden test 3", program)


PROBLEMS = {
    "1/A": {"id": "1/A", "title": "Sum of digits", "description": "compute the sum of digits of n", "tags": ["math"], "rating": 800},
    "2/A": {"id": "2/A", "title": "Digit sum again", "description": "sum the digits of a number n", "tags": ["math"], "rating": 900},
    "3/A": {"id": "3/A", "title": "Graph walk", "description": "find a path in a graph with edges", "tags": ["graphs"], "rating": 1500},
    "4/A": {"id": "4/A", "title": "Shortest path", "description": "shortest path between graph vertices", "tags": ["graphs"], "rating": 1600},
    "5/A": {"id": "5/A", "title": "Strings", "description": "reverse a string of letters", "tags": ["strings"], "rating": 800},
}


def round_record(eid, number, before_evidence, result, feedback, fallback=False, diagnosis="loop bound"):
    gate = {"decision": "accept"}
    attempts = [] if fallback else [{"parsed": {"diagnosis": diagnosis, "feedback": feedback}, "gatekeeper": gate}]
    return {"type": "round", "episode_id": eid, "condition": "A1-1", "problem_id": "1/A", "starter_id": "9",
            "round": number, "evidence": before_evidence, "verifier_result": result, "teacher_attempts": attempts,
            "delivered_feedback": "try again" if fallback else feedback, "fallback": fallback, "program_before": "x=1"}


def test_records_come_from_delivered_feedback_with_outcomes():
    wa3 = {"passed": False, "failure": {"kind": "wrong_answer", "test": 3, "sample": None}}
    wa5 = {"passed": False, "failure": {"kind": "wrong_answer", "test": 5, "sample": None}}
    trace = [
        round_record("e1", 1, "Your program passed all samples but failed hidden test 3: wrong answer.", wa3, "f1"),
        round_record("e1", 2, "Your program passed all samples but failed hidden test 3: wrong answer.", wa5, "f2"),
        round_record("e1", 3, "Your program passed all samples but failed hidden test 5: wrong answer.", wa5, "", fallback=True),
        round_record("e1", 4, "Your program passed all samples but failed hidden test 5: wrong answer.", {"passed": True},
                     "f4", diagnosis="use `s[n-1]`"),
        {"type": "episode", "episode_id": "e1"},
        round_record("e2", 1, "Sample 1: wrong answer.", {"passed": True}, "unfinished episode"),
    ]
    records = build_records(trace, PROBLEMS)
    assert [(r.round, r.outcome) for r in records] == [(1, "same_failure"), (2, "different_failure"), (4, "passed")]
    assert records[2].diagnosis is None  # a diagnosis with code is dropped
    assert all(r.problem_id == "1/A" for r in records)
    assert [r.round for r in pools(records)["a"]] == [4]


def test_small_tag_groups_fall_back_to_failure_kind():
    records = [rec(f"r{i}", f"{i}/A") for i in range(3)] + [rec("g", "9/A", tags=("graphs",))]
    groups = group_records(records)
    assert ("math", "wrong_answer") in groups and (FALLBACK, "wrong_answer") in groups
    assert [r.record_id for r in groups[(FALLBACK, "wrong_answer")]] == ["g"]


def test_lessons_need_support_from_three_problems_and_no_code():
    ids = {"R1": rec("a", "1/A"), "R2": rec("b", "2/A", outcome="same_failure"), "R3": rec("c", "3/A"), "R4": rec("d", "1/A")}
    reply = json.dumps({"lessons": [
        {"text": "Point to the failing case, not the fix.", "supporting_records": ["R1", "R2", "R3", "R99"]},
        {"text": "Mention edge cases.", "supporting_records": ["R1", "R4"]},
        {"text": "Say `x = y + 1`.", "supporting_records": ["R1", "R2", "R3"]},
        {"text": "point to the failing case, NOT the fix", "supporting_records": ["R1", "R2", "R3"]},
    ]})
    kept, dropped = validate("math", "wrong_answer", reply, ids)
    assert [l.text for l in kept] == ["Point to the failing case, not the fix."]
    assert kept[0].supporting_problems == 3 and (kept[0].helped, kept[0].not_helped) == (2, 1)
    assert kept[0].status == "pending_review"
    assert sorted(d["reason"] for d in dropped) == ["contains code", "duplicate", "supported by 1 problems"]
    assert validate("math", "wrong_answer", "not json", ids)[0] == []


def test_bm25_matches_a_hand_computation():
    index = BM25({"a": "x y", "b": "x"})
    # idf(y) = ln(1 + (2 - 1 + 0.5) / (1 + 0.5)) = ln 2; doc a length 2, average 1.5
    norm = 1.5 * (1 - 0.75 + 0.75 * 2 / 1.5)
    assert index.scores("y")["a"] == pytest.approx(math.log(2) * 2.5 / (1 + norm))
    assert index.scores("y")["b"] == 0


def test_retrieval_ranks_records_by_diagnosis_never_the_current_problem():
    from tagent.memory.retrieval import record_index

    pool = [rec("own", "1/A", diagnosis="prints an extra line before the answer"),
            rec("extra", "2/A", diagnosis="prints an extra line of debugging output"),
            rec("extra2", "2/A", diagnosis="prints an extra line"),
            rec("rte", "3/A", kind="runtime_error", diagnosis="index out of range on the last element"),
            rec("div", "4/A", diagnosis="integer division truncates the average"),
            rec("loop", "5/A", diagnosis="the loop stops one step early")]
    index = record_index(pool)
    chosen = retrieve_records(index, pool, PROBLEMS["1/A"], "case", "wrong_answer", "the program prints an extra line")
    assert chosen[0].problem_id == "2/A" and all(r.problem_id != "1/A" for r in chosen)
    assert len({r.problem_id for r in chosen}) == len(chosen) == K  # one record per problem
    runtime = retrieve_records(index, pool, PROBLEMS["1/A"], "case", "runtime_error", "index out of range")
    assert runtime[0].record_id == "rte"
    assert chosen == retrieve_records(index, pool, PROBLEMS["1/A"], "case", "wrong_answer", "the program prints an extra line")


def lesson(lid, tag, kind="wrong_answer", status="approved", support=3, text=None):
    return Lesson(lid, tag, kind, text or f"lesson {lid}", [], support, 1, 1, status)


def test_lesson_selection_matches_tags_then_fallback_and_caps():
    lessons = [lesson("m1", "math", support=4), lesson("m2", "math"), lesson("f1", FALLBACK), lesson("g", "graphs"),
               lesson("p", "math", status="pending_review"), lesson("t", "math", kind="timeout")]
    assert [l.lesson_id for l in select_lessons(lessons, ["math"], "wrong_answer")] == ["m1", "m2", "f1"]
    assert len(select_lessons(lessons, ["math"], "wrong_answer", cap=2)) == 2


def test_placebo_is_unrelated_and_reproducible():
    from tagent.memory.retrieval import record_index

    pool_a = [rec("r2", "2/A", diagnosis="prints an extra line"), rec("r3", "3/A", diagnosis="graph edge missed"),
              rec("r4", "4/A", diagnosis="path not shortest"), rec("r5", "5/A", diagnosis="string reversed wrongly")]
    lessons = [lesson("m", "math"), lesson("g", "graphs"), lesson("s", "strings")]
    index = record_index(pool_a)
    args = (index, PROBLEMS["1/A"], "case", "wrong_answer", "prints an extra line", pool_a, lessons, 2)
    records, chosen = placebo(*args, exclude_nearest=1)
    assert "2/A" not in {r.problem_id for r in records}  # the nearest by diagnosis is excluded
    assert all(l.tag != "math" for l in chosen) and len(chosen) == 2
    assert (records, chosen) == placebo(*args, exclude_nearest=1)


def test_rendered_memory_shows_no_program():
    text = render_memory([rec("a", "2/A", program="SECRET_PROGRAM = 42")], [lesson("m", "math")], show_outcome=True)
    assert "SECRET_PROGRAM" not in text and "Outcome: the student's next program passed." in text


def test_snapshot_is_hashed_read_only_and_tamper_evident(tmp_path):
    records, lessons = [rec("a", "2/A")], [lesson("m", "math")]
    value = write_snapshot(tmp_path / "snap", records, lessons, {"run": "x"})
    loaded = load_snapshot(tmp_path / "snap")
    assert loaded.content_sha256 == value and loaded.records[0] == records[0]
    assert not os.access(tmp_path / "snap" / "records.jsonl", os.W_OK)
    with pytest.raises(FileExistsError):
        write_snapshot(tmp_path / "snap", records, lessons, {})
    path = tmp_path / "snap" / "lessons.jsonl"
    os.chmod(path, 0o644)
    path.write_text(path.read_text().replace("lesson m", "changed"))
    with pytest.raises(ValueError, match="changed"):
        load_snapshot(tmp_path / "snap")


def test_provider_gives_each_condition_its_components(tmp_path):
    records = [rec("r2", "2/A", diagnosis="extra output line"), rec("r3", "3/A", diagnosis="graph edge"),
               rec("r4", "4/A", outcome="same_failure", diagnosis="extra output line printed"),
               rec("r5", "5/A", diagnosis="string reversed")]
    lessons = [lesson("m", "math"), lesson("g", "graphs")]
    write_snapshot(tmp_path / "snap", records, lessons, {})
    snapshot = load_snapshot(tmp_path / "snap")
    # Only 5 toy problems, so the placebo excludes the 1 nearest instead of 20.
    by = {c: MemoryProvider(snapshot, c, "a", placebo_exclude=1)(PROBLEMS["1/A"], "case", "wrong_answer", "print(1)", "extra output line")
          for c in ("A1-R", "A1-L", "A1-2", "A1-P")}
    assert by["A1-R"]["records"] and not by["A1-R"]["lessons"]
    assert by["A1-L"]["lessons"] == ["m"] and not by["A1-L"]["records"]
    assert by["A1-2"]["records"] == by["A1-R"]["records"] and by["A1-2"]["lessons"] == ["m"]
    assert "r4" not in by["A1-R"]["records"]  # pool (a) holds passed records only
    assert by["A1-P"]["lessons"] == ["g"] and by["A1-P"]["records"]
    # The best diagnosis match is r4, whose feedback did not help: only pool (b) can show it.
    pool_a = MemoryProvider(snapshot, "A1-R", "a")(PROBLEMS["1/A"], "case", "wrong_answer", "print(1)", "extra output line printed")
    pool_b = MemoryProvider(snapshot, "A1-R", "b")(PROBLEMS["1/A"], "case", "wrong_answer", "print(1)", "extra output line printed")
    assert pool_b["records"][0] == "r4" and "r4" not in pool_a["records"]
    assert "did not help" in pool_b["text"]
    with pytest.raises(ValueError):
        MemoryProvider(snapshot, "A1-1", "a")
