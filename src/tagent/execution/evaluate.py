"""Run one Codeforces submission against its problem's tests and report.

evaluate_submission() returns an execution record: the problem, the
submitted program, what each test did when run in the sandbox, and whether
the program passes. It is for researchers inspecting data. It contains the
expected outputs of every test, so it must never be given to the teacher or
student agent; they receive information views instead
(docs/plans/A1_DATA_FUNCTIONS_PLAN.md Section 3.5).

Problems in the Test split are refused unless allow_test=True: Test data
must not be seen during training or development (DECISIONS.md, 2026-10-14).
"""

from collections import Counter
from datetime import datetime, timezone

from tagent.data.codeforces import load_problem, load_submission, split_of
from tagent.execution.sandbox import Limits, grade

# Provisional: 3x the problem's time limit (golden-solution plan V6, not yet decided)
TIME_MULTIPLIER = 3


class SplitAccessRefused(PermissionError):
    """The submission belongs to a Test-split problem."""


def _clip(text, limit):
    if text is None or limit is None or len(text) <= limit:
        return text
    return text[:limit] + f"\n... [{len(text) - limit} more characters]"


def normalize_newlines(text):
    """Convert Windows and old Mac line endings to "\n"."""
    return (text or "").replace("\r\n", "\n").replace("\r", "\n")


def limits_for(problem):
    """Sandbox limits derived from the problem's own limits."""
    memory = int(problem["memory_limit"] or 256)
    return Limits(time_s=float(problem["time_limit"] or 2) * TIME_MULTIPLIER, memory_mb=memory,
                  container_memory_mb=max(512, memory + 256))


def evaluate_submission(submission_id, allow_test=False, max_chars=2000):
    """Return the execution record of one submission as a JSON-ready dict.

    max_chars truncates each input, expected output, stdout, and stderr in
    the record (None keeps them whole); grading always uses the full text.
    """
    submission = load_submission(submission_id)
    if submission is None:
        raise LookupError(f"submission {submission_id} is not in the Codeforces subset in use")
    problem_id = submission["problem_id"]
    problem = load_problem(problem_id)
    split = split_of(problem_id)
    if split == "test" and not allow_test:
        raise SplitAccessRefused(f"problem {problem_id} is in the Test split; Test data must not be seen "
                               "during development (pass allow_test=True only for final evaluation)")
    if problem["input_mode"] != "stdio":
        raise NotImplementedError(f"problem {problem_id} reads its input from a file; not supported yet")

    official = problem["official_tests"] or []
    # The dataset stores tests with Windows line endings. Codeforces judges on
    # Windows, where Python reads "\r\n" as "\n"; on Linux input() would keep
    # the "\r" and wrongly fail correct programs, so inputs are normalized.
    tests = [{"id": i, "input": normalize_newlines(t["input"]), "expected": t["output"]}
             for i, t in enumerate(official, start=1)]
    limits = limits_for(problem)
    run = grade(submission["source"], tests, "stdio", limits)
    has_checker = bool((problem["generated_checker"] or "").strip())

    results = []
    for test, result in zip(tests, run.results):
        verdict = result["verdict"]
        if verdict == "wrong_answer" and has_checker:
            verdict = "needs_checker"  # several answers may be correct; a mismatch is not proof of failure
        results.append({
            "test": test["id"],
            "verdict": verdict,
            "status": result["status"],
            "time_s": result["time_s"],
            "returncode": result["returncode"],
            "input": _clip(test["input"], max_chars),
            "expected": _clip(test["expected"], max_chars),
            "stdout": _clip(result.get("stdout"), max_chars),
            "stderr": _clip(result.get("stderr"), max_chars) or "",
        })

    counts = Counter(r["verdict"] for r in results)
    failed = [r["test"] for r in results if r["verdict"] not in ("pass", "needs_checker")]
    if run.infrastructure_error:
        passes = None
    elif failed:
        passes = False
    elif counts.get("needs_checker"):
        passes = None  # cannot tell without the checker
    else:
        passes = len(results) == len(tests) and len(tests) > 0
    codeforces_ok = submission["verdict"] == "OK"
    first_failure = failed[0] if failed else None
    passed_before = int(submission["passedTestCount"] or 0)

    return {
        "record": "execution record for researcher inspection; never give it to the teacher or student agent",
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "submission": {
            "submission_id": submission["submission_id"],
            "problem_id": problem_id,
            "language": submission["programmingLanguage"],
            "codeforces_verdict": submission["verdict"],
            "codeforces_passed_tests": passed_before,
            "codeforces_testset": submission["testset"],
            "submitted_utc": datetime.fromtimestamp(submission["creationTimeSeconds"], timezone.utc).isoformat(),
        },
        "problem": {
            "problem_id": problem_id,
            "title": problem["title"],
            "split": split,
            "rating": problem["rating"],
            "tags": problem["tags"],
            "time_limit_s": problem["time_limit"],
            "memory_limit_mb": problem["memory_limit"],
            "statement": problem["description"],
            "input_format": problem["input_format"],
            "output_format": problem["output_format"],
            "note": problem["note"],
            "examples": problem["examples"],
            "has_checker": has_checker,
        },
        "program": submission["source"],
        "execution": {
            "image": run.image,
            "python": run.python,
            "uid": run.uid,
            "limits": run.limits,
            "time_multiplier": TIME_MULTIPLIER,
            "comparison": "whitespace-separated tokens",
            "input_line_endings": "normalized to \\n",
            "infrastructure_error": run.infrastructure_error,
        },
        "summary": {
            "tests": len(tests),
            "passes_all_tests": passes,
            "verdicts": dict(counts),
            "first_failed_test": first_failure,
            "failed_tests": failed,
            "agrees_with_codeforces": None if passes is None else (
                passes if codeforces_ok else (not passes and first_failure == passed_before + 1)
            ),
        },
        "tests": results,
    }
