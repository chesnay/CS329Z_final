"""Keep only Python 3 submissions whose problem is verifiable.

Reads the raw submissions written by scripts/ingest_codeforces_submissions.py and the problem
metadata of the Hugging Face dataset open-r1/codeforces. A problem is
verifiable when, as defined on the dataset card, it is executable and has
either complete official tests or generated tests. Submissions to problems
that are not verifiable, or that are absent from open-r1/codeforces, are
dropped.

Raw data is not modified. The result and a manifest recording the source
revision and exclusion counts are written to data/interim/.
"""

import json
import os
from collections import Counter
from datetime import datetime, timezone

import pyarrow.compute as pc
import pyarrow.dataset as pds
import pyarrow.parquet as pq
from datasets import load_dataset
from huggingface_hub import HfApi

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUT_DIR = os.path.join(PROJECT_ROOT, "data", "raw", "open-r1_codeforces-submissions")
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "data", "interim", "codeforces_python3_verifiable")

PROBLEM_DATASET = "open-r1/codeforces"
PROBLEM_COLUMNS = ["id", "executable", "official_tests_complete", "generated_tests"]


def is_verifiable(problem):
    return bool(problem["executable"]) and (
        bool(problem["official_tests_complete"]) or (problem["generated_tests"] or 0) > 0
    )


def exclusion_reason(problem):
    if problem is None:
        return "problem not in open-r1/codeforces"
    if not problem["executable"]:
        return "not executable"
    return "no complete official tests and no generated tests"


def load_problems(revision):
    """Return {problem id: (publisher split, metadata)} for the default config."""
    problems = {}
    for split in ["train", "test"]:
        rows = load_dataset(
            PROBLEM_DATASET, "default", split=split, revision=revision,
            streaming=True, columns=PROBLEM_COLUMNS,
        )
        for row in rows:
            problems[row["id"]] = (split, row)
    return problems


def main():
    if os.path.isdir(OUTPUT_DIR) and os.listdir(OUTPUT_DIR):
        raise SystemExit(f"Output directory is not empty, refusing to overwrite: {OUTPUT_DIR}")
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Pin the problem metadata to the current dataset commit and record it
    revision = HfApi().dataset_info(PROBLEM_DATASET).sha
    print(f"Loading problem metadata from {PROBLEM_DATASET} at revision {revision}...")
    problems = load_problems(revision)

    print(f"Reading submissions from {INPUT_DIR}...")
    input_files = sorted(
        os.path.join(INPUT_DIR, name) for name in os.listdir(INPUT_DIR) if name.endswith(".parquet")
    )
    submissions = pds.dataset(input_files, format="parquet").to_table()
    problem_ids = submissions["problem_id"].to_pylist()

    keep = []
    excluded_submissions = Counter()
    excluded_problems = {}
    kept_by_split = Counter()
    for problem_id in problem_ids:
        split, problem = problems.get(problem_id, (None, None))
        if problem is not None and is_verifiable(problem):
            keep.append(True)
            kept_by_split[split] += 1
        else:
            keep.append(False)
            reason = exclusion_reason(problem)
            excluded_submissions[reason] += 1
            excluded_problems[problem_id] = reason

    kept = submissions.filter(keep)
    out_path = os.path.join(OUTPUT_DIR, "submissions.parquet")
    pq.write_table(kept, out_path)

    manifest = {
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "script": "scripts/filter_codeforces_verifiable.py",
        "input": os.path.relpath(INPUT_DIR, PROJECT_ROOT),
        "output": os.path.relpath(out_path, PROJECT_ROOT),
        "problem_dataset": PROBLEM_DATASET,
        "problem_dataset_config": "default",
        "problem_dataset_revision": revision,
        "verifiable_rule": "executable and (official_tests_complete or generated_tests > 0)",
        "input_submissions": submissions.num_rows,
        "input_problems": len(set(problem_ids)),
        "kept_submissions": kept.num_rows,
        "kept_problems": len(pc.unique(kept["problem_id"])),
        "kept_submissions_by_publisher_split": dict(kept_by_split),
        "kept_submissions_by_language": dict(Counter(kept["programmingLanguage"].to_pylist())),
        "excluded_submissions_by_reason": dict(excluded_submissions),
        "excluded_problems_by_reason": dict(Counter(excluded_problems.values())),
        "excluded_problem_ids": dict(sorted(excluded_problems.items())),
    }
    manifest_path = os.path.join(OUTPUT_DIR, "manifest.json")
    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=2)

    print(f"Kept {manifest['kept_submissions']} submissions on {manifest['kept_problems']} problems → {out_path}")
    print(f"Excluded submissions by reason: {manifest['excluded_submissions_by_reason']}")
    print(f"Manifest → {manifest_path}")


if __name__ == "__main__":
    main()
