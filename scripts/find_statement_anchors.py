"""Find an accepted program that passes the stored official tests.

The problems are the unresolved rows of instruction_audit_from_solution.jsonl.
Accepted programs are tried from shortest to longest until one passes every
stored test, or until the OK programs run out. That program is the anchor.
A problem with no anchor is a test-file problem: this script lists it and
does not change its statement.

The output is data/example_code/instruction_anchors.jsonl. Each line has the
problem id, rating, how many OK programs were tried, and the anchor submission
id. The source text is not written. A later run skips a problem that already
has a line without an error.

Example:
    uv run python scripts/find_statement_anchors.py --workers 8
"""

import argparse
import json
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import pyarrow.parquet as pq

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.data.codeforces import split_of
from tagent.data.instruction_check import ensure_train, first_passing_submission

SUBSET_DIR = os.path.join(PROJECT_ROOT, "data", "interim", "codeforces_official_subset")
PROBLEMS_PATH = os.path.join(SUBSET_DIR, "problems.parquet")
SUBMISSIONS_PATH = os.path.join(SUBSET_DIR, "submissions.parquet")
FROM_SOLUTION_AUDIT = os.path.join(
    PROJECT_ROOT, "data", "example_code", "instruction_audit_from_solution.jsonl"
)
ANCHOR_PATH = os.path.join(PROJECT_ROOT, "data", "example_code", "instruction_anchors.jsonl")
TIMEOUT = 8


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--workers", type=int, default=8, help="problems graded at once (default 8)")
    parser.add_argument("--audit", default=FROM_SOLUTION_AUDIT)
    parser.add_argument("--output", default=ANCHOR_PATH)
    args = parser.parse_args()
    if args.workers < 1:
        raise SystemExit("workers must be at least 1")

    problem_ids = _unresolved_ids(args.audit)
    for problem_id in problem_ids:
        ensure_train(problem_id, split_of(problem_id))
    done = _finished_ids(args.output)
    pending = [problem_id for problem_id in problem_ids if problem_id not in done]
    print(f"{len(problem_ids)} unresolved, skipping {len(problem_ids) - len(pending)} already recorded", flush=True)
    if not pending:
        _print_summary(args.output)
        return

    problems = _load_problems(pending)
    programs = _ok_programs(pending)
    lock = threading.Lock()
    started = time.time()

    def search(problem_id):
        problem = problems[problem_id]
        rows = programs.get(problem_id, [])
        began = time.time()
        try:
            submission_id, tried = first_passing_submission(
                rows, problem["official_tests"] or [], timeout=TIMEOUT
            )
        except Exception as error:
            return {
                "problem_id": problem_id,
                "rating": problem.get("rating"),
                "error": f"{type(error).__name__}: {error}",
                "seconds": round(time.time() - began, 1),
            }
        unique = len({row["source"] for row in rows if row.get("source")})
        anchor_len = None
        if submission_id is not None:
            for row in rows:
                if row["submission_id"] == submission_id:
                    anchor_len = len(row["source"])
                    break
        return {
            "problem_id": problem_id,
            "rating": problem.get("rating"),
            "n_ok": len(rows),
            "n_unique": unique,
            "n_tried": tried,
            "anchor_submission_id": submission_id,
            "anchor_source_len": anchor_len,
            "seconds": round(time.time() - began, 1),
        }

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(search, problem_id) for problem_id in pending]
        for future in as_completed(futures):
            record = future.result()
            with lock:
                _append(args.output, record)
            anchor = record.get("anchor_submission_id")
            label = "error" if record.get("error") else ("anchor " + str(anchor) if anchor else "no anchor")
            print(
                f"{record['problem_id']} {label} "
                f"tried {record.get('n_tried', '-')}/{record.get('n_ok', '-')} "
                f"in {record.get('seconds')}s",
                flush=True,
            )
    print(f"finished in {round(time.time() - started, 1)}s", flush=True)
    _print_summary(args.output)


def _unresolved_ids(path):
    latest = {}
    order = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            record = json.loads(line)
            problem_id = record["problem_id"]
            if problem_id not in latest:
                order.append(problem_id)
            latest[problem_id] = record["status"]
    return [problem_id for problem_id in order if latest[problem_id] == "unresolved"]


def _finished_ids(path):
    latest = {}
    if not os.path.isfile(path):
        return set()
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                record = json.loads(line)
                latest[record["problem_id"]] = record
    return {problem_id for problem_id, record in latest.items() if not record.get("error")}


def _load_problems(problem_ids):
    table = pq.read_table(
        PROBLEMS_PATH,
        columns=["id", "rating", "official_tests"],
        filters=[("id", "in", problem_ids)],
    )
    by_id = {row["id"]: row for row in table.to_pylist()}
    missing = [problem_id for problem_id in problem_ids if problem_id not in by_id]
    if missing:
        raise SystemExit("Not in the official subset: " + ", ".join(missing))
    return by_id


def _ok_programs(problem_ids):
    table = pq.read_table(
        SUBMISSIONS_PATH,
        columns=["problem_id", "submission_id", "verdict", "source"],
        filters=[("problem_id", "in", problem_ids), ("verdict", "==", "OK")],
    )
    grouped = {}
    for row in table.to_pylist():
        source = row.get("source") or ""
        if not source.strip():
            continue
        grouped.setdefault(row["problem_id"], []).append({
            "submission_id": int(row["submission_id"]),
            "source": source,
        })
    for rows in grouped.values():
        rows.sort(key=lambda item: (len(item["source"]), item["submission_id"]))
    return grouped


def _append(path, record):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def _print_summary(path):
    latest = {}
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    record = json.loads(line)
                    latest[record["problem_id"]] = record
    anchored = [record for record in latest.values() if record.get("anchor_submission_id")]
    missing = [record["problem_id"] for record in latest.values() if not record.get("error") and not record.get("anchor_submission_id")]
    errors = [record["problem_id"] for record in latest.values() if record.get("error")]
    print(f"anchors {len(anchored)}, no anchor {len(missing)}, errors {len(errors)}", flush=True)
    if missing:
        print("no anchor: " + ", ".join(sorted(missing, key=_problem_key)), flush=True)


def _problem_key(problem_id):
    contest, index = problem_id.split("/")
    return (int(contest), index)


if __name__ == "__main__":
    main()
