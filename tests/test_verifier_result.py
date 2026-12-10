"""The Harbor verifier writes a structured result (handover D4, build plan W1b).

The verifier is rendered from a synthetic problem and run on the host against
small programs written in this file. These programs are trusted test fixtures,
not student code; student programs only run inside the Harbor container.

    uv run pytest tests/test_verifier_result.py -v
"""

import importlib.util
import json
import os
import subprocess
import sys

import pytest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODULE_PATH = os.path.join(PROJECT_ROOT, "data", "example_code", "export_harbor_task.py")
SECRET_INPUT = "424242"
SECRET_OUTPUT = "SECRET-EXPECTED-777"

# Two samples (tests 1 and 2), then two hidden tests. The program must print
# the input number doubled, except hidden test 4 whose answer is a marker that
# must never appear in a result for a hidden failure.
PROBLEM = {
    "time_limit": 0.2,
    "examples": [
        {"input": "1\n", "output": "2\n"},
        {"input": "5\n", "output": "10\n"},
    ],
    "official_tests": [
        {"input": "1\n", "output": "2\n"},
        {"input": "5\n", "output": "10\n"},
        {"input": "7\n", "output": "14\n"},
        {"input": f"{SECRET_INPUT}\n", "output": f"{SECRET_OUTPUT}\n"},
    ],
}


def load_module():
    spec = importlib.util.spec_from_file_location("export_harbor_task", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def exporter():
    return load_module()


@pytest.fixture
def run(exporter, tmp_path):
    """Write the verifier for PROBLEM and return a function that runs a program."""
    tests_dir = tmp_path / "tests"
    tests_dir.mkdir()
    (tests_dir / "test_outputs.py").write_text(exporter.render_verifier(PROBLEM), encoding="utf-8")
    (tests_dir / "official_tests.json").write_text(json.dumps(PROBLEM["official_tests"]), encoding="utf-8")

    def _run(source, name="solution.py"):
        program = tmp_path / name
        if source is not None:
            program.write_text(source, encoding="utf-8")
        result_path = tmp_path / "logs" / "result.json"
        completed = subprocess.run(
            [sys.executable, str(tests_dir / "test_outputs.py"), str(program), str(result_path)],
            capture_output=True,
            text=True,
            timeout=60,
        )
        result = json.loads(result_path.read_text(encoding="utf-8"))
        return completed, result

    return _run


DOUBLE = "n = int(input())\nprint(2 * n)\n"


def test_sample_numbers_match_inputs_not_positions(exporter):
    problem = {
        "examples": [{"input": "5\n", "output": "10\n"}, {"input": "99\n", "output": "x\n"}],
        "official_tests": [{"input": "1"}, {"input": " 5 "}, {"input": "7"}],
    }
    assert exporter.sample_numbers(problem) == {2: 1}


def test_a_passing_program(run):
    completed, result = run(DOUBLE.replace("print(2 * n)", f"print('{SECRET_OUTPUT}' if n == {SECRET_INPUT} else 2 * n)"))
    assert completed.returncode == 0
    assert result["passed"] is True
    assert result["failure"] is None
    assert result["tests_total"] == result["tests_passed"] == 4
    assert result["schema"] == "tagent-verifier-result-v1"


def test_wrong_answer_on_a_sample_keeps_the_output(run):
    completed, result = run("n = int(input())\nprint(2 * n if n == 1 else 3)\n")
    assert completed.returncode == 1
    assert "test 2: wrong answer" in completed.stderr
    failure = result["failure"]
    assert (failure["test"], failure["sample"], failure["kind"]) == (2, 2, "wrong_answer")
    assert failure["stdout"] == "3\n"
    assert result["tests_passed"] == 1


def test_wrong_answer_on_a_hidden_test_keeps_nothing_of_the_test(run):
    completed, result = run(f"n = int(input())\nprint(2 * n if n != {SECRET_INPUT} else 'nope')\n")
    failure = result["failure"]
    assert (failure["test"], failure["sample"], failure["kind"]) == (4, None, "wrong_answer")
    assert failure["stdout"] is None and failure["stderr"] is None
    text = json.dumps(result)
    assert SECRET_INPUT not in text and SECRET_OUTPUT not in text and "nope" not in text


def test_runtime_error_on_a_hidden_test_keeps_only_type_and_line(run):
    source = (
        "n = int(input())\n"
        "values = [1, 2, 3]\n"
        f"if n == 7:\n"
        f"    print(values[n], 'secret detail {SECRET_INPUT}')\n"
        "print(2 * n)\n"
    )
    completed, result = run(source)
    failure = result["failure"]
    assert (failure["test"], failure["sample"], failure["kind"]) == (3, None, "runtime_error")
    assert failure["exception_type"] == "IndexError"
    assert failure["line"] == 4
    assert failure["exit_code"] == 1
    assert failure["stderr"] is None and failure["stdout"] is None
    assert "list index out of range" not in json.dumps(result)
    # The raw traceback stays on stderr for researchers.
    assert "IndexError" in completed.stderr


def test_runtime_error_on_a_sample_keeps_the_traceback_and_partial_output(run):
    source = "print('partial')\nraise ValueError('bad input')\n"
    _, result = run(source)
    failure = result["failure"]
    assert (failure["test"], failure["sample"], failure["kind"]) == (1, 1, "runtime_error")
    assert failure["exception_type"] == "ValueError"
    assert failure["line"] == 2
    assert "bad input" in failure["stderr"]
    assert failure["stdout"] == "partial\n"


def test_syntax_error_is_a_runtime_error_with_type_and_line(run):
    _, result = run("n = int(input(\nprint(n)\n")
    failure = result["failure"]
    assert failure["kind"] == "runtime_error"
    assert failure["exception_type"] == "SyntaxError"
    assert failure["line"] in (1, 2)


def test_timeout_on_a_sample(run):
    _, result = run("import time\nprint('started', flush=True)\ntime.sleep(5)\n")
    failure = result["failure"]
    assert (failure["test"], failure["sample"], failure["kind"]) == (1, 1, "timeout")
    assert failure["time_limit_sec"] == pytest.approx(0.6)


def test_missing_program(run):
    completed, result = run(None, name="absent.py")
    assert completed.returncode == 1
    assert result["passed"] is False
    assert result["failure"]["kind"] == "missing_program"


def test_long_output_is_bounded(run):
    _, result = run("print('x' * 200000)\n")
    assert len(result["failure"]["stdout"]) == 65536
