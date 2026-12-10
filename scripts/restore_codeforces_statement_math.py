"""Write the statement-math repair into the Codeforces subset in use.

The raw download stays the published text. This rewrites description,
input_format, output_format, note, and interaction_format in
data/interim/codeforces_official_subset/problems.parquet. Examples, official
tests, the editorial, and submissions are not statement fields and are copied
through. The same function still runs when a statement is shown.

A second run changes nothing and does not rewrite the file.

Example:
    uv run python scripts/restore_codeforces_statement_math.py
"""

import json
import os
import sys
from datetime import datetime, timezone

import pyarrow.parquet as pq

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.data.statement_math import STATEMENT_FIELDS, restore_statement_table

SUBSET_DIR = os.path.join(PROJECT_ROOT, "data", "interim", "codeforces_official_subset")
PROBLEMS_PATH = os.path.join(SUBSET_DIR, "problems.parquet")
MANIFEST_PATH = os.path.join(SUBSET_DIR, "manifest.json")
ROW_GROUP_PROBLEMS = 4


def main():
    if not os.path.isfile(PROBLEMS_PATH):
        raise SystemExit(f"Missing {PROBLEMS_PATH}. Run scripts/filter_codeforces_official_subset.py first.")

    original = pq.read_table(PROBLEMS_PATH)
    group_sizes = _row_group_sizes(PROBLEMS_PATH)
    restored, fields_changed, problems_changed = restore_statement_table(original)
    if fields_changed == 0:
        print(f"Statement fields already repaired in {PROBLEMS_PATH}")
        return

    temporary = PROBLEMS_PATH + ".tmp"
    try:
        pq.write_table(restored, temporary, compression="zstd", row_group_size=ROW_GROUP_PROBLEMS)
        written = pq.read_table(temporary)
        _check_round_trip(original, restored, written)
        if _row_group_sizes(temporary) != group_sizes:
            raise SystemExit("Row groups changed; the original file was left in place.")
        os.replace(temporary, PROBLEMS_PATH)
    finally:
        if os.path.exists(temporary):
            os.remove(temporary)

    _update_manifest(fields_changed, problems_changed)
    print(
        f"Repaired {fields_changed} statement fields on {problems_changed} problems "
        f"in {PROBLEMS_PATH}"
    )


def _row_group_sizes(path):
    parquet = pq.ParquetFile(path)
    return [parquet.metadata.row_group(index).num_rows for index in range(parquet.metadata.num_row_groups)]


def _check_round_trip(original, restored, written):
    if written.schema != original.schema:
        raise SystemExit("Schema changed; the original file was left in place.")
    if written.num_rows != original.num_rows:
        raise SystemExit("Row count changed; the original file was left in place.")
    for name in original.column_names:
        expected = restored.column(name) if name in STATEMENT_FIELDS else original.column(name)
        if written.column(name).to_pylist() != expected.to_pylist():
            raise SystemExit(f"Column {name} did not round-trip; the original file was left in place.")


def _update_manifest(fields_changed, problems_changed):
    with open(MANIFEST_PATH) as handle:
        manifest = json.load(handle)
    manifest["statement_math"] = {
        "applied_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "script": "scripts/restore_codeforces_statement_math.py",
        "function": "tagent.data.statement_math.restore_statement_math",
        "fields": list(STATEMENT_FIELDS),
        "fields_changed": fields_changed,
        "problems_changed": problems_changed,
    }
    manifest["files_bytes"]["problems.parquet"] = os.path.getsize(PROBLEMS_PATH)
    temporary = MANIFEST_PATH + ".tmp"
    with open(temporary, "w") as handle:
        json.dump(manifest, handle, indent=2)
        handle.write("\n")
    os.replace(temporary, MANIFEST_PATH)


if __name__ == "__main__":
    main()
