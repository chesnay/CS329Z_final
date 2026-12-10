"""Examples for listing incorrect Codeforces submissions and opening one by number.

Reads data/interim/codeforces_official_subset/. No Docker.

    uv run pytest tests/integration/test_show_example.py -v
"""

import importlib.util
import os

import pytest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODULE_PATH = os.path.join(PROJECT_ROOT, "data", "example_code", "show_example.py")


def load_module():
    spec = importlib.util.spec_from_file_location("show_example", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def viewer():
    return load_module()


def test_lists_incorrect_submissions_for_630k(viewer):
    submissions = viewer.load_submissions("630/K")
    incorrect = viewer.incorrect_submissions(submissions)
    assert [row["submission_id"] for row in incorrect] == [
        "217126120",
        "217401536",
        "217402095",
        "219083281",
        "221952668",
    ]
    assert {row["verdict"] for row in incorrect} == {"WRONG_ANSWER"}
    assert all(row["verdict"] != "OK" for row in incorrect)


def test_opens_an_incorrect_program_by_submission_number(viewer):
    submissions = viewer.load_submissions("630/K")
    row = viewer.find_submission(submissions, "217126120")
    assert row is not None
    assert row["verdict"] == "WRONG_ANSWER"
    assert row["passedTestCount"] == 0
    assert row["source"].startswith("n = int(input())")


def test_an_accepted_submission_is_not_an_incorrect_answer(viewer):
    submissions = viewer.load_submissions("630/K")
    row = viewer.find_submission(submissions, 16156177)
    assert row["verdict"] == "OK"
    assert row not in viewer.incorrect_submissions(submissions)


def test_runtime_error_submission_on_4a(viewer):
    submissions = viewer.load_submissions("4/A")
    row = viewer.find_submission(submissions, "208939622")
    assert row["verdict"] == "RUNTIME_ERROR"
    assert row["passedTestCount"] == 0
    assert "def wtml" in row["source"]


def test_submission_from_another_problem_is_absent(viewer):
    submissions = viewer.load_submissions("630/K")
    assert viewer.find_submission(submissions, "208939622") is None
