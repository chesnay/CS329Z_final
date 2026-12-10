"""Download the problem metadata of open-r1/codeforces (default config).

Downloads only data/*.parquet (problem statements, examples, official tests,
tags, rating, editorial, checker; about 2.8 GB). The generated tests (about
115 GB) and the verifiable subsets, which can be recomputed from the default
config, are not downloaded.

The source is pinned to the dataset commit current at run time, recorded in
manifest.json. The script refuses to write into a non-empty directory.
"""

import json
import os
from datetime import datetime, timezone

from huggingface_hub import HfApi, snapshot_download

SOURCE_DATASET = "open-r1/codeforces"
PATTERN = "data/*.parquet"

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "data", "raw", "open-r1_codeforces")


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    existing = [name for name in os.listdir(OUTPUT_DIR) if name != ".gitkeep"]
    if existing:
        raise SystemExit(f"Output directory is not empty, refusing to overwrite: {OUTPUT_DIR}")

    revision = HfApi().dataset_info(SOURCE_DATASET).sha
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    print(f"Downloading {PATTERN} from {SOURCE_DATASET} at revision {revision}...")
    snapshot_download(
        SOURCE_DATASET,
        repo_type="dataset",
        revision=revision,
        allow_patterns=[PATTERN],
        local_dir=OUTPUT_DIR,
    )

    data_dir = os.path.join(OUTPUT_DIR, "data")
    files = {name: os.path.getsize(os.path.join(data_dir, name)) for name in sorted(os.listdir(data_dir))}
    manifest = {
        "started_utc": started,
        "finished_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "script": "scripts/ingest_codeforces_problems.py",
        "source_dataset": SOURCE_DATASET,
        "source_config": "default",
        "source_revision": revision,
        "pattern": PATTERN,
        "files_bytes": files,
    }
    with open(os.path.join(OUTPUT_DIR, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)

    print(f"Done. {len(files)} files, {sum(files.values()) / 1e9:.2f} GB → {data_dir}/")


if __name__ == "__main__":
    main()
