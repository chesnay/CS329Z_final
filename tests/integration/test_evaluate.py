"""Tests for evaluate_submission on real Codeforces Train submissions.

Needs Docker Desktop running and the Codeforces subset and split in data/.

    uv run pytest tests/integration/test_evaluate.py -v
"""

import json

import pytest

from tagent.execution import sandbox
from tagent.execution.evaluate import SplitAccessRefused, evaluate_submission, normalize_newlines


@pytest.fixture(scope="module", autouse=True)
def require_docker():
    assert sandbox.docker_available(), "Docker is not running: start Docker Desktop (these tests must not be skipped)"


def test_normalize_newlines():
    assert normalize_newlines("code\r\nedoc\r\n") == "code\nedoc\n"
    assert normalize_newlines("a\rb") == "a\nb"
    assert normalize_newlines(None) == ""


def test_accepted_submission_passes():
    record = evaluate_submission("29812655")  # 58/A, Train, Codeforces OK
    assert record["summary"]["passes_all_tests"] is True
    assert record["summary"]["agrees_with_codeforces"] is True
    assert record["problem"]["split"] == "train"
    json.dumps(record)  # the record is JSON-serializable


def test_windows_line_endings_regression():
    # 41/A reads strings with input(); before inputs were normalized, the stray
    # "\r" made test 1 fail although Codeforces passed tests 1-9
    record = evaluate_submission("46407778")
    assert record["summary"]["first_failed_test"] == 10
    assert record["summary"]["agrees_with_codeforces"] is True


def test_runtime_error_is_reported():
    record = evaluate_submission("184002463")  # 58/A, Codeforces RUNTIME_ERROR on test 1
    assert record["summary"]["passes_all_tests"] is False
    assert record["tests"][0]["verdict"] == "error"
    assert record["tests"][0]["stderr"]


def test_test_split_is_refused():
    with pytest.raises(SplitAccessRefused):
        evaluate_submission("204917965")  # 3/C is in the Test split


def test_unknown_submission():
    with pytest.raises(LookupError):
        evaluate_submission("1")
