"""The instruction check grades a fake model and does not call OpenRouter."""

import json
import os
import threading
import time

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from tagent.data.instruction_check import (
    CODER_32B,
    CODER_FIRST,
    CODER_SMART,
    _adds_only_math_markup,
    correct_from_solution,
    find_anchor,
    first_passing_submission,
    ids_already_checked,
    apply_statement_updates,
    build_solve_prompt,
    check_problem,
    ensure_train,
    propose_from_solution,
    require_models,
    clean_unsolved,
    rest_train_problem_ids,
    retry_unsolved,
    smart_trials,
    solve_with_smart,
    run_checks,
    save_statement_updates,
    updates_from_records,
)

PASS = "```python\nprint(input())\n```"
FAIL = "```python\nprint('no')\n```"
HIDDEN = "secret-output"


def _problem():
    return {
        "id": "114/A",
        "title": "Cifera",
        "time_limit": 2,
        "memory_limit": 256,
        "description": "petricium stands for number k2",
        "input_format": "one integer",
        "output_format": "one integer",
        "note": "",
        "interaction_format": "",
        "examples": [{"input": "1\n", "output": "1\n"}],
        "official_tests": [{"input": "9\n", "output": "9\n"}],
    }


def _scripted(replies):
    calls = []

    def complete(model, prompt):
        calls.append((model, prompt))
        return replies[len(calls) - 1]

    return complete, calls


def test_first_model_pass_does_not_change_the_statement():
    problem = _problem()
    complete, calls = _scripted([PASS])
    record = check_problem(problem, complete, write=True)
    assert record["status"] == "usable"
    assert record["passed_at"] == "first"
    assert record["diff"] is None
    assert record["written"] is False
    assert len(calls) == 1
    assert calls[0][0] == CODER_FIRST
    assert updates_from_records([record]) == {}


def test_stronger_model_pass_keeps_the_stored_statement():
    complete, calls = _scripted([FAIL, PASS])
    record = check_problem(_problem(), complete, write=True)
    assert record["status"] == "usable"
    assert record["passed_at"] == "32b"
    assert [step["passed"] for step in record["steps"]] == [False, True]
    assert calls[0][1] == calls[1][1]
    assert calls[1][0] == CODER_32B
    assert updates_from_records([record]) == {}


def test_accepted_correction_changes_only_statement_fields():
    corrected = (
        '{"description": "petricium stands for number k^{2}", '
        '"input_format": "one integer", "output_format": "one integer", '
        '"note": "", "interaction_format": "", "program": "print(input())"}'
    )
    complete, _calls = _scripted([FAIL, FAIL, corrected])
    problem = _problem()
    record = check_problem(problem, complete, write=True)
    assert record["status"] == "amended"
    assert record["written"] is True
    assert record["diff"]["description"]["to"] == "petricium stands for number k^{2}"
    table = _table(problem)
    revised = apply_statement_updates(table, updates_from_records([record]))
    assert revised.column("description").to_pylist() == [
        "petricium stands for number k^{2}",
        "105 + 106",
    ]
    assert revised.column("examples").to_pylist() == table.column("examples").to_pylist()
    assert revised.column("official_tests").to_pylist() == table.column("official_tests").to_pylist()
    assert revised.column("editorial").to_pylist() == ["leave", "leave"]


def test_correction_without_write_is_only_reported():
    corrected = '{"description": "petricium stands for number k^{2}", "program": "print(input())"}'
    complete, _calls = _scripted([FAIL, FAIL, corrected])
    record = check_problem(_problem(), complete, write=False)
    assert record["status"] == "would_amend"
    assert record["written"] is False
    assert updates_from_records([record]) == {}


def test_correction_that_contains_a_hidden_output_is_refused():
    problem = _problem()
    problem["official_tests"] = [{"input": HIDDEN + "\n", "output": HIDDEN + "\n"}]
    corrected = (
        '{"description": "petricium stands for number k^{2}\\n' + HIDDEN + '", '
        '"program": "print(input())"}'
    )
    complete, _calls = _scripted([FAIL, FAIL, corrected])
    record = check_problem(problem, complete, write=True)
    assert record["status"] == "unresolved"
    assert record["steps"][-1]["reason"] == "hidden_output"
    assert updates_from_records([record]) == {}


def test_prompt_does_not_contain_an_official_test_output():
    problem = _problem()
    problem["official_tests"] = [{"input": "9\n", "output": HIDDEN + "\n"}]
    prompt = build_solve_prompt(problem)
    assert HIDDEN not in prompt
    assert "k2" in prompt
    assert "Sample 1 input" in prompt


def test_dev_and_test_problems_are_refused():
    with pytest.raises(SystemExit, match="test"):
        ensure_train("1/A", "test")
    with pytest.raises(SystemExit, match="dev"):
        ensure_train("2/A", "dev")
    with pytest.raises(SystemExit, match="not in a split"):
        ensure_train("3/A", None)
    ensure_train("114/A", "train")


def test_workers_overlap_and_record_every_problem():
    state = {"in_flight": 0, "max_in_flight": 0}
    gate = threading.Lock()

    def complete(model, prompt):
        with gate:
            state["in_flight"] += 1
            state["max_in_flight"] = max(state["max_in_flight"], state["in_flight"])
        time.sleep(0.15)
        with gate:
            state["in_flight"] -= 1
        return PASS

    problems = []
    for index in range(8):
        problem = _problem()
        problem["id"] = f"{index}/A"
        problems.append(problem)
    seen = []
    run_checks(problems, complete, workers=4, on_record=seen.append, write=False, timeout=5)
    assert [record["status"] for record in seen] == ["usable"] * 8
    assert {record["problem_id"] for record in seen} == {problem["id"] for problem in problems}
    assert state["max_in_flight"] >= 3


def _problem_with_solution():
    problem = _problem()
    problem["description"] = "petricium stands for number k2. " + ("The game uses this rule. " * 8)
    problem["_working_source"] = "def secret_solution_marker_abcdefghij():\n    return 1\n"
    return problem


def test_solution_guided_fix_is_kept_when_the_smart_model_solves_it():
    problem = _problem_with_solution()
    corrected = problem["description"].replace("k2", "k^{2}")
    calls = []

    def complete(model, prompt):
        calls.append((model, prompt))
        if model == CODER_32B:
            return json.dumps({"description": corrected})
        return PASS

    record = correct_from_solution(problem, complete, write=True)
    assert record["status"] == "amended"
    assert calls[0][0] == CODER_32B
    assert "secret_solution_marker_abcdefghij" in calls[0][1]
    assert calls[1][0] == CODER_SMART
    assert "secret_solution_marker_abcdefghij" not in calls[1][1]
    assert "Working solution" not in calls[1][1]
    assert updates_from_records([record])["114/A"]["description"] == corrected


def test_a_shortened_statement_is_not_given_to_the_solver():
    problem = _problem_with_solution()
    calls = []

    def complete(model, prompt):
        calls.append(model)
        return json.dumps({"description": "Gerald is into Art"})

    record = correct_from_solution(problem, complete, write=True)
    assert record["status"] == "unresolved"
    assert record["steps"][-1]["reason"] == "shortened"
    assert calls == [CODER_32B]
    assert updates_from_records([record]) == {}


def test_formula_markup_keeps_spaces_and_existing_braces():
    assert _adds_only_math_markup("x = A × 10B", "x = A × 10^{B}")
    assert _adds_only_math_markup("0 ≤ d < 10100", "0 ≤ d < 10^{100}")
    assert not _adds_only_math_markup("between 0 and 9", "between0 and 9")
    assert not _adds_only_math_markup("All the |p_{i} - p_{i+1}|", "All the |pi - pi+1|")
    assert not _adds_only_math_markup("10^{6}", "10^6")


def test_anchor_is_the_first_program_that_passes():
    tests = [{"input": "9\n", "output": "9\n"}]
    assert find_anchor(["print('no')", "print(input())"], tests, timeout=5) == "print(input())"
    assert find_anchor(["print('no')"], tests, timeout=5) is None


def test_first_passing_submission_skips_duplicate_sources():
    tests = [{"input": "9\n", "output": "9\n"}]
    programs = [
        {"submission_id": 1, "source": "print('no')"},
        {"submission_id": 2, "source": "print('no')"},
        {"submission_id": 3, "source": "print(input())"},
    ]
    assert first_passing_submission(programs, tests, timeout=5) == (3, 2)
    assert first_passing_submission(programs[:1], tests, timeout=5) == (None, 1)


def test_propose_keeps_a_formula_without_calling_the_solver():
    problem = _problem_with_solution()
    calls = []

    def complete(model, prompt):
        calls.append(model)
        return json.dumps({"description": problem["description"].replace("k2", "k^{2}")})

    record = propose_from_solution(problem, complete, write=True)
    assert record["status"] == "candidate"
    assert record["written"] is False
    assert record["steps"][0]["reason"] == "formula"
    assert calls == [CODER_32B]
    assert "k^{2}" in record["diff"]["description"]["to"]
    assert updates_from_records([record]) == {}


def test_retry_saves_a_formula_only_when_the_smart_model_solves_it():
    problem = _problem_with_solution()
    calls = []

    def complete(model, prompt):
        calls.append((model, prompt))
        if model == CODER_32B:
            return json.dumps({"description": problem["description"].replace("k2", "k^{2}")})
        return PASS

    record = retry_unsolved(problem, complete, write=True)
    assert record["status"] == "amended"
    assert record["written"] is True
    assert calls[0][0] == CODER_32B
    assert "secret_solution_marker_abcdefghij" in calls[0][1]
    assert calls[1][0] == CODER_SMART
    assert "secret_solution_marker_abcdefghij" not in calls[1][1]
    assert "k^{2}" in calls[1][1]
    assert updates_from_records([record])["114/A"]["description"].count("k^{2}") == 1


def test_retry_solves_the_stored_statement_when_the_edit_is_not_a_formula():
    problem = _problem_with_solution()
    calls = []

    def complete(model, prompt):
        calls.append((model, prompt))
        if model == CODER_32B:
            return json.dumps({"description": problem["description"].replace("number k2", "numberk^{2}")})
        return FAIL

    record = retry_unsolved(problem, complete, write=True)
    assert record["status"] == "unresolved"
    assert record["steps"][0]["reason"] == "not_a_formula"
    assert record["steps"][1]["role"] == "solve"
    assert calls[1][0] == CODER_SMART
    assert "numberk" not in calls[1][1]
    assert "secret_solution_marker_abcdefghij" not in calls[1][1]
    assert updates_from_records([record]) == {}


def test_retry_keeps_a_pass_on_the_stored_statement():
    problem = _problem_with_solution()

    def complete(model, prompt):
        if model == CODER_32B:
            return json.dumps({"description": problem["description"]})
        return PASS

    record = retry_unsolved(problem, complete, write=True)
    assert record["status"] == "usable"
    assert record["steps"][0]["reason"] == "no_change"
    assert record["written"] is False
    assert updates_from_records([record]) == {}


def test_smart_trials_stop_at_the_first_pass_and_hide_the_solution():
    problem = _problem_with_solution()
    calls = []

    def complete(model, prompt):
        calls.append((model, prompt))
        return PASS

    record = smart_trials(problem, complete, trials=3, write=True)
    assert record["status"] == "usable"
    assert record["n_tried"] == 1
    assert record["n_passed"] == 1
    assert record["written"] is False
    assert calls == [(CODER_SMART, calls[0][1])]
    assert "secret_solution_marker_abcdefghij" not in calls[0][1]
    assert updates_from_records([record]) == {}


def test_smart_trials_try_three_times_when_every_attempt_fails():
    problem = _problem()
    calls = []

    def complete(model, prompt):
        calls.append(model)
        return FAIL

    record = smart_trials(problem, complete, trials=3)
    assert record["status"] == "unresolved"
    assert record["n_tried"] == 3
    assert record["n_passed"] == 0
    assert calls == [CODER_SMART, CODER_SMART, CODER_SMART]


def test_clean_unsolved_does_not_retest_a_non_formula():
    problem = _problem_with_solution()
    calls = []

    def complete(model, prompt):
        calls.append(model)
        return json.dumps({"description": problem["description"].replace("number k2", "numberk^{2}")})

    record = clean_unsolved(problem, complete, write=True, trials=3)
    assert record["status"] == "unresolved"
    assert record["steps"][0]["reason"] == "not_a_formula"
    assert calls == [CODER_SMART]
    assert updates_from_records([record]) == {}


def test_clean_unsolved_saves_a_formula_when_a_later_trial_passes():
    problem = _problem_with_solution()
    calls = []

    def complete(model, prompt):
        calls.append((model, prompt))
        if len(calls) == 1:
            return json.dumps({"description": problem["description"].replace("k2", "k^{2}")})
        if len(calls) == 2:
            return FAIL
        return PASS

    record = clean_unsolved(problem, complete, write=True, trials=3)
    assert record["status"] == "amended"
    assert record["written"] is True
    assert "secret_solution_marker_abcdefghij" in calls[0][1]
    assert "secret_solution_marker_abcdefghij" not in calls[1][1]
    assert "k^{2}" in calls[1][1]
    assert len(calls) == 3
    assert updates_from_records([record])["114/A"]["description"].count("k^{2}") == 1


def test_rest_train_ids_keep_unsolved_train_problems():
    train = ["1/A", "2/A", "3/B", "9/A"]
    solved = {"2/A"}
    assert rest_train_problem_ids(train, solved, skipped=["9/A"]) == ["1/A", "3/B"]


def test_smart_solve_uses_the_statement_and_does_not_write():
    problem = _problem_with_solution()
    calls = []

    def complete(model, prompt):
        calls.append((model, prompt))
        return PASS

    record = solve_with_smart(problem, complete, write=True)
    assert record["status"] == "usable"
    assert record["passed_at"] == "smart"
    assert record["written"] is False
    assert record["diff"] is None
    assert calls == [(CODER_SMART, calls[0][1])]
    assert "secret_solution_marker_abcdefghij" not in calls[0][1]
    assert "Working solution" not in calls[0][1]
    assert updates_from_records([record]) == {}


def test_smart_solve_without_a_program_is_unresolved():
    problem = _problem()

    def complete(model, prompt):
        return "I cannot solve this."

    record = solve_with_smart(problem, complete)
    assert record["status"] == "unresolved"
    assert record["steps"][0]["reason"] == "unreadable"
    assert record["written"] is False


def test_propose_keeps_a_glued_edit_as_unresolved():
    problem = _problem_with_solution()

    def complete(model, prompt):
        return json.dumps({"description": problem["description"].replace("number k2", "numberk^{2}")})

    record = propose_from_solution(problem, complete)
    assert record["status"] == "unresolved"
    assert record["steps"][0]["reason"] == "not_a_formula"
    assert record["diff"]["description"]["to"]
    assert record["written"] is False


def test_removing_a_repaired_subscript_is_not_saved():
    problem = _problem_with_solution()
    problem["description"] = "All the |p_{i} - p_{i+1}| values differ. " + ("Keep this sentence. " * 6)
    calls = []

    def complete(model, prompt):
        calls.append(model)
        return json.dumps({"description": problem["description"].replace("p_{i}", "pi")})

    record = correct_from_solution(problem, complete, write=True)
    assert record["steps"][-1]["reason"] == "not_a_formula"
    assert calls == [CODER_32B]
    assert updates_from_records([record]) == {}


def test_a_statement_that_quotes_the_solution_is_refused():
    problem = _problem_with_solution()
    leaked = problem["description"].replace("k2", "k^{2}") + "\n" + problem["_working_source"]

    def complete(model, prompt):
        return json.dumps({"description": leaked})

    record = correct_from_solution(problem, complete, write=True)
    assert record["steps"][-1]["reason"] == "solution_leak"
    assert updates_from_records([record]) == {}


def test_a_finished_audit_row_is_not_repeated():
    records = [
        {"problem_id": "1/A", "status": "usable"},
        {"problem_id": "13/A", "status": "error"},
        {"problem_id": "13/A", "status": "unresolved"},
        {"problem_id": "32/B", "status": "error"},
    ]
    assert ids_already_checked(records) == {"1/A", "13/A"}


def test_missing_catalog_model_is_refused():
    with pytest.raises(SystemExit, match="qwen-2.5-coder-32b"):
        require_models({CODER_FIRST})


def test_saved_parquet_keeps_samples_and_official_tests(tmp_path):
    problem = _problem()
    path = os.path.join(tmp_path, "problems.parquet")
    pq.write_table(_table(problem), path, compression="zstd", row_group_size=4)
    before = pq.read_table(path)
    corrected = '{"description": "petricium stands for number k^{2}", "program": "print(input())"}'
    complete, _calls = _scripted([FAIL, FAIL, corrected])
    record = check_problem(problem, complete, write=True)
    save_statement_updates(path, updates_from_records([record]))
    after = pq.read_table(path)
    assert after.column("description").to_pylist()[0] == "petricium stands for number k^{2}"
    assert after.column("description").to_pylist()[1] == "105 + 106"
    assert after.column("examples").to_pylist() == before.column("examples").to_pylist()
    assert after.column("official_tests").to_pylist() == before.column("official_tests").to_pylist()
    assert after.column("editorial").to_pylist() == before.column("editorial").to_pylist()


def _table(problem):
    return pa.table({
        "id": [problem["id"], "75/A"],
        "description": [problem["description"], "105 + 106"],
        "input_format": [problem["input_format"], "two integers"],
        "output_format": [problem["output_format"], "one integer"],
        "note": [None, None],
        "interaction_format": [None, None],
        "examples": [problem["examples"], [{"input": "2\n", "output": "2\n"}]],
        "official_tests": [problem["official_tests"], [{"input": "3\n", "output": "3\n"}]],
        "editorial": ["leave", "leave"],
    })
