"""The repair export keeps every submission in its problem's split.

    uv run pytest tests/integration/test_export_harbor_task.py -v
"""

import importlib.util
import json
import os

import pytest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODULE_PATH = os.path.join(PROJECT_ROOT, "data", "example_code", "export_harbor_task.py")


def load_module():
    spec = importlib.util.spec_from_file_location("export_harbor_task", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def exporter():
    return load_module()


def test_every_problem_is_in_one_split(exporter):
    assert exporter.check_problem_split() == []
    counts = {name: len(ids) for name, ids in exporter.load_split_ids().items()}
    assert counts == {"train": 538, "dev": 185, "test": 178}


def test_submissions_inherit_the_problem_split(exporter):
    assert exporter.submission_split("630/K") == "train"
    submissions = exporter.load_submissions("630/K")
    assert len(submissions) == 37
    assert {exporter.submission_split(row["problem_id"]) for row in submissions} == {"train"}


def test_failed_dataset_keeps_a_problem_in_one_split(exporter, tmp_path):
    manifest = exporter.build_failed_dataset(tmp_path)
    assert manifest["cases"]["train"] > manifest["cases"]["dev"] > 0
    assert manifest["cases"]["test"] > 0
    seen = {}
    failed_630 = []
    for name in ("train", "dev", "test"):
        for line in open(tmp_path / f"{name}.jsonl", encoding="utf-8"):
            case = json.loads(line)
            assert case["verdict"] != "OK"
            assert case["split"] == name
            previous = seen.get(case["problem_id"])
            assert previous in (None, name)
            seen[case["problem_id"]] = name
            if case["problem_id"] == "630/K":
                failed_630.append(case["submission_id"])
    assert seen["630/K"] == "train"
    assert sorted(failed_630) == [
        "217126120",
        "217401536",
        "217402095",
        "219083281",
        "221952668",
    ]


def test_instruction_restores_flattened_math(exporter):
    problem = exporter.load_problem("630/K")
    faulty = {"submission_id": "217401536", "verdict": "WRONG_ANSWER", "passedTestCount": 1}
    text = exporter.render_instruction(problem, faulty, "try again")
    assert "1 ≤ n ≤ 10^{18}" in text
    assert "≤ 1018" not in text
    difference = exporter.load_problem("347/A")
    restored = exporter.render_instruction(difference, faulty, "try again")
    assert "(x_{n-1} - x_{n})" in restored
    assert "x_{r+1} < y_{r+1}" in restored
    assert "(xn - 1 - xn)" not in restored


def test_reexport_replaces_the_teacher_comment(exporter, tmp_path):
    out = tmp_path / "train" / "630_A__210960985"
    exporter.export_harbor_task("630/A", "210960985", str(out))
    first = (out / "instruction.md").read_text(encoding="utf-8")
    assert "\n## Teacher feedback\n\ntry again\n" in first
    exporter.export_harbor_task(
        "630/A",
        "210960985",
        str(out),
        feedback="The sample is 5 squared. Check a much larger n.",
    )
    updated = (out / "instruction.md").read_text(encoding="utf-8")
    assert "The sample is 5 squared. Check a much larger n." in updated
    assert "\n## Teacher feedback\n\ntry again\n" not in updated
    with pytest.raises(SystemExit, match="not this task"):
        exporter.export_harbor_task("630/K", "217126120", str(out))


def test_instruction_has_the_statement_and_not_the_accepted_program(exporter):
    problem = exporter.load_problem("630/K")
    submissions = exporter.load_submissions("630/K")
    faulty = exporter.find_submission(submissions, "217126120")
    golden = exporter.working_solution(submissions)
    text = exporter.render_instruction(problem, faulty, feedback="Check integer division.")
    assert "\n## Teacher feedback\n\nCheck integer division.\n" in text
    assert "\n## Teacher feedback\n\ntry again\n" not in text
    default = exporter.render_instruction(problem, faulty)
    blank = exporter.render_instruction(problem, faulty, feedback="  ")
    assert "\n## Teacher feedback\n\ntry again\n" in default
    assert blank == default
    assert "WRONG_ANSWER" in text
    assert golden["source"].strip() not in text
    assert exporter.hidden_output_leaks(text, problem) == []


def test_a_sample_input_line_is_not_a_hidden_output(exporter):
    problem = {
        "examples": [{"input": "4\n1 2 1 1\n", "output": "1\n"}],
        "official_tests": [
            {"input": "x", "output": "4\n"},
            {"input": "y", "output": "SECRET\n"},
        ],
    }
    instruction = "Sample 2 input:\n4\n1 2 1 1\n\nSample 2 output:\n1\n"
    assert exporter.hidden_output_leaks(instruction, problem) == []
    assert exporter.hidden_output_leaks(instruction + "SECRET\n", problem) == ["SECRET"]


def test_a_sample_output_line_is_not_a_hidden_output(exporter):
    problem = {
        "examples": [{"input": "3 1\n", "output": "1\n1\n1\n"}],
        "official_tests": [{"input": "3 1", "output": "1\n1\n1\n"}, {"input": "z", "output": "1\n"}],
    }
    instruction = "Sample 1 output:\n1\n1\n1\n"
    assert exporter.hidden_output_leaks(instruction, problem) == []
    assert exporter.hidden_output_leaks(instruction + "SECRET\n", {**problem, "official_tests": problem["official_tests"] + [{"input": "q", "output": "SECRET"}]}) == ["SECRET"]
