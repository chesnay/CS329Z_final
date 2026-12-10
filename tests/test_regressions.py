"""Regression measure (secondary, descriptive). No model or sandbox call.

    uv run pytest tests/test_regressions.py -v
"""

from tagent.episode.regressions import episode_regressions, summarize


def rnd(eid, cond, k, passed):
    result = None if passed is None else {"tests_passed": passed, "tests_total": 10}
    return {"type": "round", "episode_id": eid, "condition": cond, "round": k, "verifier_result": result}


def ep(eid, cond, problem):
    return {"type": "episode", "episode_id": eid, "condition": cond, "problem_id": problem, "starter_id": 7}


def test_rounds_compare_with_the_previous_program_and_round_one_with_the_starter():
    trace = [rnd("b", "A1-1", 1, 2), rnd("b", "A1-1", 2, 6), rnd("b", "A1-1", 3, 4), rnd("b", "A1-1", 4, None),
             rnd("b", "A1-1", 5, 3), ep("b", "A1-1", "1/A"),
             rnd("c", "A1-2", 1, 5), rnd("c", "A1-2", 2, 10), ep("c", "A1-2", "1/A"),
             rnd("x", "A1-2", 1, 0)]  # unfinished: ignored
    per = episode_regressions(trace, {("1/A", "7"): 3}, ["A1-1", "A1-2"])
    # b: 3->2 worse, 2->6 better, 6->4 worse, None skipped (previous kept), 4->3 worse
    assert per["b"] == {"condition": "A1-1", "problem_id": "1/A", "starter_id": "7", "compared": 4,
                        "regressed": 3, "improved": 1}
    assert per["c"]["regressed"] == 0 and per["c"]["improved"] == 2 and "x" not in per
    result = summarize(per, "A1-1", "A1-2")
    assert result["conditions"]["A1-1"]["round_regression_rate"] == 0.75
    assert result["episode_regression_difference"]["difference"] == -1.0


def test_unknown_starter_result_skips_round_one_only():
    per = episode_regressions([rnd("b", "A1-1", 1, 2), rnd("b", "A1-1", 2, 1), ep("b", "A1-1", "1/A")], {}, ["A1-1"])
    assert per["b"]["compared"] == 1 and per["b"]["regressed"] == 1
