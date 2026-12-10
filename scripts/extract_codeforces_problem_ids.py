"""List the distinct problem IDs of the raw Codeforces Python 3 submissions.

Reads the submissions written by scripts/ingest_codeforces_submissions.py and
writes each problem ID once, one per line, to
data/interim/codeforces_python3_problem_ids/problem_ids.txt, sorted by contest
number and then problem index (``4/A``, ``4/B``, ``10/A``, ...). IDs are
written as they appear in the submissions; some are aliases of another
problem ID in open-r1/codeforces.

Raw data is not modified. A manifest records the source revision and counts.

Example:
    uv run python scripts/extract_codeforces_problem_ids.py
"""

import json
import os
import re
from datetime import datetime, timezone

import pyarrow.compute as pc
import pyarrow.dataset as pds

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INPUT_DIR = os.path.join(PROJECT_ROOT, "data", "raw", "open-r1_codeforces-submissions")
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "data", "interim", "codeforces_python3_problem_ids")


def sort_key(problem_id):
    """Order by contest number, then index; IDs of another form go last."""
    match = re.fullmatch(r"(\d+)/(\w+)", problem_id)
    if match:
        return (0, int(match.group(1)), match.group(2))
    return (1, 0, problem_id)


def main():
    if os.path.isdir(OUTPUT_DIR) and os.listdir(OUTPUT_DIR):
        raise SystemExit(f"Output directory is not empty, refusing to overwrite: {OUTPUT_DIR}")

    input_files = sorted(
        os.path.join(INPUT_DIR, name) for name in os.listdir(INPUT_DIR) if name.endswith(".parquet")
    )
    if not input_files:
        raise SystemExit(f"No submissions in {INPUT_DIR}. Run scripts/ingest_codeforces_submissions.py first.")

    print(f"Reading problem IDs from {len(input_files)} files in {INPUT_DIR}...")
    column = pds.dataset(input_files, format="parquet").to_table(columns=["problem_id"]).column(0)
    problem_ids = sorted(pc.unique(column).to_pylist(), key=sort_key)

    # Downloads made before the ingest script wrote a manifest have none;
    # their source revision is then recorded as unknown (null)
    source_manifest = os.path.join(INPUT_DIR, "manifest.json")
    source = {}
    if os.path.isfile(source_manifest):
        with open(source_manifest) as f:
            source = json.load(f)

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_path = os.path.join(OUTPUT_DIR, "problem_ids.txt")
    with open(out_path, "w") as f:
        f.writelines(problem_id + "\n" for problem_id in problem_ids)

    manifest = {
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "script": "scripts/extract_codeforces_problem_ids.py",
        "input": os.path.relpath(INPUT_DIR, PROJECT_ROOT),
        "output": os.path.relpath(out_path, PROJECT_ROOT),
        "source_dataset": source.get("source_dataset", "open-r1/codeforces-submissions"),
        "source_revision": source.get("source_revision"),
        "input_submissions": len(column),
        "problem_ids": len(problem_ids),
    }
    manifest_path = os.path.join(OUTPUT_DIR, "manifest.json")
    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=2)

    print(f"Wrote {len(problem_ids)} distinct problem IDs from {len(column)} submissions → {out_path}")
    print(f"Manifest → {manifest_path}")


if __name__ == "__main__":
    main()
