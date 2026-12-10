"""Run a Codeforces submission in the sandbox and print its execution record.

Prints JSON with the problem, the submitted program, each test's input,
expected output, actual output, errors, and verdict, and whether the
program passes all official tests (src/tagent/execution/evaluate.py). The
program runs in the Docker sandbox, so Docker Desktop must be running.

The record contains expected outputs of every test: it is for researchers,
never for the teacher or student agent. Test-split problems are refused
unless --allow-test is given (final evaluation only).

Examples:
    uv run python scripts/evaluate_codeforces_submission.py 204917965 --summary
    uv run python scripts/evaluate_codeforces_submission.py 204917965 --failed-only > record.json
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from tagent.execution.evaluate import evaluate_submission  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("submission_id", help="Codeforces submission ID, e.g. 204917965")
    parser.add_argument("--summary", action="store_true", help="print the summary and failed tests only, not the full record")
    parser.add_argument("--failed-only", action="store_true", help="list only tests that did not pass")
    parser.add_argument("--max-chars", type=int, default=2000, help="truncate each input/output in the record (0 = no limit)")
    parser.add_argument("--allow-test", action="store_true", help="allow Test-split problems (final evaluation only)")
    args = parser.parse_args()

    try:
        record = evaluate_submission(args.submission_id, allow_test=args.allow_test, max_chars=args.max_chars or None)
    except (LookupError, PermissionError, NotImplementedError) as error:
        raise SystemExit(str(error))
    if args.failed_only or args.summary:
        record["tests"] = [t for t in record["tests"] if t["verdict"] != "pass"]
    if args.summary:
        record = {k: record[k] for k in ("submission", "execution", "summary", "tests")}
        record["problem"] = "omitted (--summary)"
        record["tests"] = record["tests"][:3]
    print(json.dumps(record, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
