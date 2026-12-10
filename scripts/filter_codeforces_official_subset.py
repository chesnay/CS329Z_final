"""Build the Codeforces subset of problems with complete official tests.

A problem is in the subset when it is verifiable, its official tests are
complete (``official_tests_complete``), it has at least one accepted
(verdict OK) and at least one rejected (any other verdict) Python 3
submission, no official test expects more than 1 MB of output, and its
statement (``description``) is not empty. Larger outputs mostly test output
speed, not the skills the study is about; rejected submissions are the
source of faulty programs; problems with an empty statement are April Fools
puzzles whose hidden rule is the task, which cannot be taught like normal
problems (DECISIONS.md, 2026-10-14). These are the problems whose candidate
golden solutions can be checked with the tests already on disk
(docs/plans/CODEFORCES_GOLDEN_VERIFICATION.md).

Reads data/interim/codeforces_python3_verifiable/submissions.parquet and the
problem files in data/interim/codeforces_problems_with_submissions/. Writes to
data/interim/codeforces_official_subset/:

    problems.parquet     every column of the selected problems, sorted by ID
                         in row groups of a few problems, so filtering on id
                         reads one problem without loading the whole file
    submissions.parquet  all Python 3 submissions to them, accepted or not,
                         sorted by problem and submission ID
    problem_ids.txt      the problem IDs, one per line
    manifest.json        inputs, revision, rule, and counts

Tests are copied unchanged. Some inputs end in "..." because "." is part of
the input (grids, dot-dash codes); they were checked on 2026-10-14 and are
complete, not truncated. Statement fields (description, input_format,
output_format, note, interaction_format) are then repaired. Examples and the
editorial stay as published. An existing subset is repaired by
scripts/restore_codeforces_statement_math.py without rebuilding this folder.

Example:
    uv run python scripts/filter_codeforces_official_subset.py
"""

import json
import os
import sys
from collections import Counter
from datetime import datetime, timezone

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.data.statement_math import STATEMENT_FIELDS, restore_statement_table
INTERIM = os.path.join(PROJECT_ROOT, "data", "interim")
SUBMISSIONS_PATH = os.path.join(INTERIM, "codeforces_python3_verifiable", "submissions.parquet")
PROBLEM_DIR = os.path.join(INTERIM, "codeforces_problems_with_submissions")
OUTPUT_DIR = os.path.join(INTERIM, "codeforces_official_subset")

# Problems per row group in problems.parquet
ROW_GROUP_PROBLEMS = 4

# A problem is excluded when any official test expects more output than this
MAX_TEST_OUTPUT_BYTES = 1_000_000


def sort_key(problem_id):
    """Order by contest number, then index."""
    contest, index = problem_id.split("/", 1)
    return (int(contest), index)


def main():
    if os.path.isdir(OUTPUT_DIR) and os.listdir(OUTPUT_DIR):
        raise SystemExit(f"Output directory is not empty, refusing to overwrite: {OUTPUT_DIR}")
    for path in (SUBMISSIONS_PATH, os.path.join(PROBLEM_DIR, "manifest.json")):
        if not os.path.isfile(path):
            raise SystemExit(f"Missing input {path}. See data/README.md for the order of the scripts.")

    submissions = pq.read_table(SUBMISSIONS_PATH)
    accepted = set(pc.unique(submissions.filter(pc.equal(submissions["verdict"], "OK"))["problem_id"]).to_pylist())
    rejected = set(pc.unique(submissions.filter(pc.not_equal(submissions["verdict"], "OK"))["problem_id"]).to_pylist())
    with open(os.path.join(PROBLEM_DIR, "manifest.json")) as f:
        source = json.load(f)
    problem_files = sorted(
        os.path.join(PROBLEM_DIR, name) for name in os.listdir(PROBLEM_DIR) if name.endswith(".parquet")
    )

    # Pass 1: choose problems, remembering where each one is stored
    # (file, row group, row)
    selected = set()
    location = {}
    reasons = Counter()
    large_output = {}
    empty_statement = []
    for path in problem_files:
        reader = pq.ParquetFile(path)
        for group in range(reader.num_row_groups):
            table = reader.read_row_group(
                group, columns=["id", "aliases", "official_tests_complete", "official_tests", "description"]
            )
            outputs = pc.list_flatten(table["official_tests"])
            output_bytes = pc.binary_length(pc.struct_field(outputs, "output")).fill_null(0).to_pylist()
            counts = pc.list_value_length(table["official_tests"]).fill_null(0).to_pylist()
            start = 0
            for row, (problem_id, aliases, complete, description) in enumerate(zip(
                table["id"].to_pylist(), table["aliases"].to_pylist(),
                table["official_tests_complete"].to_pylist(), table["description"].to_pylist(),
            )):
                largest = max(output_bytes[start:start + counts[row]], default=0)
                start += counts[row]
                location[problem_id] = (path, group, row)
                if set(aliases or []) & accepted:
                    raise SystemExit(f"Submissions use an alias of {problem_id}; alias mapping is not implemented.")
                if not complete:
                    reasons["official tests incomplete"] += 1
                elif problem_id not in accepted:
                    reasons["no accepted Python 3 submission"] += 1
                elif largest > MAX_TEST_OUTPUT_BYTES:
                    reasons["a test output over 1 MB"] += 1
                    large_output[problem_id] = largest
                elif problem_id not in rejected:
                    reasons["no rejected Python 3 submission"] += 1
                elif not (description or "").strip():
                    reasons["empty statement (April Fools puzzle)"] += 1
                    empty_statement.append(problem_id)
                else:
                    selected.add(problem_id)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Pass 2: copy the selected problems sorted by ID as a string, a few per
    # row group. The sorted order gives each row group a narrow ID range, so
    # a reader filtering on id skips the other row groups.
    problems_path = os.path.join(OUTPUT_DIR, "problems.parquet")
    schema = pq.read_schema(problem_files[0])
    tests = 0
    statement_fields_changed = 0
    statement_problems_changed = 0
    ordered = sorted(selected)
    with pq.ParquetWriter(problems_path, schema, compression="zstd") as writer:
        for start in range(0, len(ordered), ROW_GROUP_PROBLEMS):
            rows = []
            for problem_id in ordered[start:start + ROW_GROUP_PROBLEMS]:
                path, group, row = location[problem_id]
                rows.append(pq.ParquetFile(path).read_row_group(group).slice(row, 1))
                tests += len(rows[-1]["official_tests"][0])
            restored, field_count, problem_count = restore_statement_table(pa.concat_tables(rows))
            statement_fields_changed += field_count
            statement_problems_changed += problem_count
            writer.write_table(restored, row_group_size=ROW_GROUP_PROBLEMS)

    # Submissions to the selected problems, sorted by problem then submission
    kept_submissions = submissions.filter(pc.is_in(submissions["problem_id"], pa.array(sorted(selected))))
    order = sorted(
        range(kept_submissions.num_rows),
        key=lambda i: (sort_key(kept_submissions["problem_id"][i].as_py()), kept_submissions["submission_id"][i].as_py()),
    )
    kept_submissions = kept_submissions.take(pa.array(order, type=pa.int64()))
    submissions_path = os.path.join(OUTPUT_DIR, "submissions.parquet")
    pq.write_table(kept_submissions, submissions_path, compression="zstd")

    ids_path = os.path.join(OUTPUT_DIR, "problem_ids.txt")
    with open(ids_path, "w") as f:
        f.writelines(problem_id + "\n" for problem_id in sorted(selected, key=sort_key))

    verdicts = Counter(kept_submissions["verdict"].to_pylist())
    manifest = {
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "script": "scripts/filter_codeforces_official_subset.py",
        "input_submissions": os.path.relpath(SUBMISSIONS_PATH, PROJECT_ROOT),
        "input_problems": os.path.relpath(PROBLEM_DIR, PROJECT_ROOT),
        "problem_dataset": source.get("source_dataset"),
        "problem_dataset_revision": source.get("source_revision"),
        "rule": "verifiable, official_tests_complete, at least one Python 3 submission with verdict OK, "
                "no official test output over max_test_output_bytes, "
                "at least one Python 3 submission with another verdict, and a non-empty description",
        "max_test_output_bytes": MAX_TEST_OUTPUT_BYTES,
        "problems": len(selected),
        "excluded_problems_by_reason": dict(reasons),
        "excluded_for_empty_statement": sorted(empty_statement, key=sort_key),
        "excluded_for_large_output": {
            problem_id: large_output[problem_id] for problem_id in sorted(large_output, key=sort_key)
        },
        "official_tests": tests,
        "submissions": kept_submissions.num_rows,
        "submissions_by_verdict": dict(verdicts.most_common()),
        "problems_with_a_not_accepted_submission": len(
            set(kept_submissions.filter(pc.not_equal(kept_submissions["verdict"], "OK"))["problem_id"].to_pylist())
        ),
        "statement_math": {
            "function": "tagent.data.statement_math.restore_statement_math",
            "fields": list(STATEMENT_FIELDS),
            "fields_changed": statement_fields_changed,
            "problems_changed": statement_problems_changed,
        },
        "files_bytes": {
            name: os.path.getsize(os.path.join(OUTPUT_DIR, name))
            for name in ("problems.parquet", "submissions.parquet", "problem_ids.txt")
        },
    }
    manifest_path = os.path.join(OUTPUT_DIR, "manifest.json")
    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=2)

    print(f"Kept {len(selected)} problems ({tests} official tests) and {kept_submissions.num_rows} submissions → {OUTPUT_DIR}")
    print(f"Excluded problems: {dict(reasons)}")
    print(f"Submissions by verdict: {dict(verdicts.most_common())}")
    print(f"Manifest → {manifest_path}")


if __name__ == "__main__":
    main()
