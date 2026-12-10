"""Keep only the Codeforces problems that have a Python 3 submission.

Reads the problem files downloaded by scripts/ingest_codeforces_problems.py and
the problem IDs listed by scripts/extract_codeforces_problem_ids.py. A problem
is kept when its ID or one of its aliases is in that list. Each input file is
written with the same name and columns to
data/interim/codeforces_problems_with_submissions/, so the publisher's
train/test split stays visible in the file names. Output uses zstd compression.

Raw data is not modified. A manifest records the source revision, the kept and
dropped counts, and the listed IDs that match no problem. Once the output has
been checked, the raw folder can be deleted to save space and recreated
exactly with scripts/ingest_codeforces_problems.py (its revision is pinned).

Example:
    uv run python scripts/filter_codeforces_problems_with_submissions.py
"""

import json
import os
from collections import Counter
from datetime import datetime, timezone

import pyarrow as pa
import pyarrow.parquet as pq

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROBLEM_DIR = os.path.join(PROJECT_ROOT, "data", "raw", "open-r1_codeforces")
IDS_PATH = os.path.join(PROJECT_ROOT, "data", "interim", "codeforces_python3_problem_ids", "problem_ids.txt")
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "data", "interim", "codeforces_problems_with_submissions")

# Rows read at a time; one large problem's tests can exceed 300 MB
BATCH_ROWS = 16


def main():
    if os.path.isdir(OUTPUT_DIR) and os.listdir(OUTPUT_DIR):
        raise SystemExit(f"Output directory is not empty, refusing to overwrite: {OUTPUT_DIR}")
    if not os.path.isfile(IDS_PATH):
        raise SystemExit(f"No problem ID list at {IDS_PATH}. Run scripts/extract_codeforces_problem_ids.py first.")

    with open(IDS_PATH) as f:
        wanted = {line.strip() for line in f if line.strip()}
    with open(os.path.join(PROBLEM_DIR, "manifest.json")) as f:
        source = json.load(f)

    data_dir = os.path.join(PROBLEM_DIR, "data")
    input_files = sorted(name for name in os.listdir(data_dir) if name.endswith(".parquet"))
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    kept_by_split = Counter()
    dropped_by_split = Counter()
    matched = set()
    output_bytes = {}
    for name in input_files:
        split = name.split("-")[0]
        reader = pq.ParquetFile(os.path.join(data_dir, name))
        out_path = os.path.join(OUTPUT_DIR, name)
        with pq.ParquetWriter(out_path, reader.schema_arrow, compression="zstd") as writer:
            for batch in reader.iter_batches(batch_size=BATCH_ROWS):
                ids = batch.column("id").to_pylist()
                aliases = batch.column("aliases").to_pylist()
                keep = []
                for problem_id, problem_aliases in zip(ids, aliases):
                    hits = {problem_id, *(problem_aliases or [])} & wanted
                    matched |= hits
                    keep.append(bool(hits))
                kept = batch.filter(pa.array(keep))
                if kept.num_rows:
                    writer.write_batch(kept)
                kept_by_split[split] += kept.num_rows
                dropped_by_split[split] += batch.num_rows - kept.num_rows
        output_bytes[name] = os.path.getsize(out_path)
        print(f"{name}: kept {output_bytes[name] / 1e6:,.0f} MB")

    unmatched = sorted(wanted - matched)
    manifest = {
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "script": "scripts/filter_codeforces_problems_with_submissions.py",
        "input_problems": os.path.relpath(data_dir, PROJECT_ROOT),
        "input_problem_ids": os.path.relpath(IDS_PATH, PROJECT_ROOT),
        "output": os.path.relpath(OUTPUT_DIR, PROJECT_ROOT),
        "source_dataset": source.get("source_dataset"),
        "source_config": source.get("source_config"),
        "source_revision": source.get("source_revision"),
        "rule": "keep a problem when its id or one of its aliases is a listed problem ID",
        "compression": "zstd",
        "listed_problem_ids": len(wanted),
        "kept_problems_by_publisher_split": dict(kept_by_split),
        "dropped_problems_by_publisher_split": dict(dropped_by_split),
        "kept_problems": sum(kept_by_split.values()),
        "dropped_problems": sum(dropped_by_split.values()),
        "unmatched_problem_ids": unmatched,
        "files_bytes": output_bytes,
    }
    manifest_path = os.path.join(OUTPUT_DIR, "manifest.json")
    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=2)

    print(f"Kept {manifest['kept_problems']} problems, dropped {manifest['dropped_problems']}; "
          f"{sum(output_bytes.values()) / 1e9:.2f} GB → {OUTPUT_DIR}")
    print(f"Listed IDs with no problem: {len(unmatched)}")
    print(f"Manifest → {manifest_path}")


if __name__ == "__main__":
    main()
