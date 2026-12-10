"""Write the problems Qwen3-Coder solved, and the submissions to those problems.

Reads the instruction audits and data/interim/codeforces_official_subset/.
A problem is kept when qwen/qwen3-coder passed its stored official tests.
Passes by the 30B or 32B coders are left out. The statement, samples, official
tests, and submissions are copied unchanged from the official subset.

Writes data/clean/:

    problems/train.parquet
    problems/dev.parquet
    problems/test.parquet
    submissions/train.parquet
    submissions/dev.parquet
    submissions/test.parquet
    manifest.json

Problem tables use the official-subset columns, sorted by contest then index,
in row groups of four. Submission tables are every Python 3 submission to
those problems, sorted by problem then submission id.

Example:
    uv run python scripts/build_clean_codeforces.py
    uv run python scripts/build_clean_codeforces.py --force
"""

import argparse
import json
import os
import shutil
import sys
from datetime import datetime, timezone

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.data.clean_codeforces import (  # noqa: E402
    CLEAN_DIR,
    solved_by_large_coder,
)
from tagent.data.codeforces import split_of  # noqa: E402
from tagent.data.instruction_check import CODER_SMART  # noqa: E402

EXAMPLE = os.path.join(PROJECT_ROOT, "data", "example_code")
SUBSET = os.path.join(PROJECT_ROOT, "data", "interim", "codeforces_official_subset")
ROW_GROUP_PROBLEMS = 4

# (audit path, split that every solved id in the file must already have).
# None means the file can contain any split; membership still comes from
# data/splits/codeforces/.
AUDITS = (
    ("instruction_audit_smart_solve.jsonl", None),
    ("instruction_audit_retry.jsonl", None),
    ("instruction_audit_retry_t04.jsonl", None),
    ("instruction_audit_from_solution.jsonl", None),
    ("instruction_statement_review.jsonl", None),
    ("instruction_audit_rest_train.jsonl", "train"),
    ("instruction_audit_rest_train_clean.jsonl", "train"),
    ("instruction_audit_heldout_dev.jsonl", "dev"),
    ("instruction_audit_heldout_dev_clean.jsonl", "dev"),
    ("instruction_audit_heldout_test.jsonl", "test"),
    ("instruction_audit_heldout_test_clean.jsonl", "test"),
)


def sort_key(problem_id):
    """Order by contest number, then index."""
    contest, index = str(problem_id).split("/", 1)
    return (int(contest), index)


def latest_records(path):
    """Return the last audit row for each problem."""
    latest = {}
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            record = json.loads(line)
            problem_id = record.get("problem_id")
            if problem_id:
                latest[problem_id] = record
    return latest


def solved_ids():
    """Return {problem id: split} for every large-coder pass, and per-file counts."""
    solved = {}
    sources = {}
    for name, expected_split in AUDITS:
        path = os.path.join(EXAMPLE, name)
        if not os.path.isfile(path):
            raise SystemExit(f"Missing audit {path}")
        passed = []
        for problem_id, record in latest_records(path).items():
            if not solved_by_large_coder(record):
                continue
            actual = split_of(problem_id)
            if actual is None:
                raise SystemExit(f"{problem_id} is not in train, dev, or test")
            if expected_split is not None and actual != expected_split:
                raise SystemExit(f"{problem_id} from {name} is {actual}, not {expected_split}")
            solved[problem_id] = actual
            passed.append(problem_id)
        sources[name] = sorted(passed, key=sort_key)
    return solved, sources


def _write_split(table, ids, id_column, path, row_group_size):
    if not ids:
        raise SystemExit(f"No rows for {path}")
    wanted = pa.array(ids)
    kept = table.filter(pc.is_in(table[id_column], wanted))
    found = set(kept[id_column].to_pylist())
    missing = [problem_id for problem_id in ids if problem_id not in found]
    if missing:
        raise SystemExit(f"Missing from the official subset: {', '.join(missing)}")
    # One problem can contribute many submissions, so sort the filtered rows.
    if id_column == "id":
        order = sorted(range(kept.num_rows), key=lambda i: sort_key(kept["id"][i].as_py()))
    else:
        order = sorted(
            range(kept.num_rows),
            key=lambda i: (
                sort_key(kept["problem_id"][i].as_py()),
                str(kept["submission_id"][i].as_py()),
            ),
        )
    kept = kept.take(pa.array(order, type=pa.int64()))
    pq.write_table(kept, path, compression="zstd", row_group_size=row_group_size)
    return kept


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--force", action="store_true", help="replace an existing data/clean directory")
    args = parser.parse_args()
    if os.path.isdir(CLEAN_DIR) and os.listdir(CLEAN_DIR) and not args.force:
        raise SystemExit(f"Output directory is not empty, refusing to overwrite: {CLEAN_DIR}")
    problems_path = os.path.join(SUBSET, "problems.parquet")
    submissions_path = os.path.join(SUBSET, "submissions.parquet")
    for path in (problems_path, submissions_path):
        if not os.path.isfile(path):
            raise SystemExit(f"Missing input {path}")

    solved, sources = solved_ids()
    by_split = {split: [] for split in ("train", "dev", "test")}
    for problem_id, split in solved.items():
        by_split[split].append(problem_id)
    for split in by_split:
        by_split[split].sort(key=sort_key)

    temporary = CLEAN_DIR + ".partial"
    if os.path.isdir(temporary):
        shutil.rmtree(temporary)
    os.makedirs(os.path.join(temporary, "problems"))
    os.makedirs(os.path.join(temporary, "submissions"))

    problems = pq.read_table(problems_path)
    submissions = pq.read_table(submissions_path)
    counts = {}
    for split, ids in by_split.items():
        problem_table = _write_split(
            problems,
            ids,
            "id",
            os.path.join(temporary, "problems", f"{split}.parquet"),
            ROW_GROUP_PROBLEMS,
        )
        submission_table = _write_split(
            submissions,
            ids,
            "problem_id",
            os.path.join(temporary, "submissions", f"{split}.parquet"),
            submissions.num_rows,
        )
        counts[split] = {
            "problems": problem_table.num_rows,
            "submissions": submission_table.num_rows,
            "problem_ids": ids,
        }
        print(f"{split}: {problem_table.num_rows} problems, {submission_table.num_rows} submissions", flush=True)

    manifest = {
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "script": "scripts/build_clean_codeforces.py",
        "model": CODER_SMART,
        "rule": "Keep a problem only when qwen/qwen3-coder wrote a program that passed the stored official tests. "
                "A pass by qwen/qwen3-coder-30b-a3b-instruct or qwen/qwen-2.5-coder-32b-instruct does not qualify. "
                "Rows whose audit status is error do not qualify.",
        "source_problems": "data/interim/codeforces_official_subset/problems.parquet",
        "source_submissions": "data/interim/codeforces_official_subset/submissions.parquet",
        "audits": {name: len(ids) for name, ids in sources.items()},
        "problems": sum(item["problems"] for item in counts.values()),
        "submissions": sum(item["submissions"] for item in counts.values()),
        "splits": counts,
    }
    with open(os.path.join(temporary, "manifest.json"), "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2)
        handle.write("\n")

    if os.path.isdir(CLEAN_DIR):
        shutil.rmtree(CLEAN_DIR)
    os.rename(temporary, CLEAN_DIR)
    print(f"Wrote {manifest['problems']} problems and {manifest['submissions']} submissions → {CLEAN_DIR}")


if __name__ == "__main__":
    main()
