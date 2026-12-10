"""Download the Python 3 submissions of open-r1/codeforces-submissions.

Streams the dataset's only split (``train``, default config) from the Hugging
Face Hub, keeps rows whose ``programmingLanguage`` is exactly ``"Python 3"``
(PyPy 3 and PyPy 3-64 are excluded), and writes them in batches of 10,000 as
train-00000.parquet, train-00001.parquet, ... to
data/raw/open-r1_codeforces-submissions/. Streaming keeps memory use low; the
full dataset (about 12.6 million rows) is read, which takes a while.

The source is pinned to the dataset commit current at run time and recorded
with per-language counts in manifest.json. The script refuses to write into
a non-empty directory, so a new acquisition never mixes with an earlier one.

Example:
    uv run python scripts/ingest_codeforces_submissions.py
"""

from datasets import load_dataset
from huggingface_hub import HfApi
import pandas as pd
import json
import os
from collections import Counter
from datetime import datetime, timezone
from tqdm import tqdm

SOURCE_DATASET = "open-r1/codeforces-submissions"

# Codeforces language labels kept. PyPy 3 and PyPy 3-64 are excluded:
# accepted PyPy solutions may exceed time limits under CPython.
LANGUAGES = {"Python 3"}

# Output directory for the filtered Parquet files, resolved from the
# repository root so the result does not depend on the working directory
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "data", "raw", "open-r1_codeforces-submissions")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Refuse to mix a new acquisition with files from an earlier one
existing = [name for name in os.listdir(OUTPUT_DIR) if name != ".gitkeep"]
if existing:
    raise SystemExit(f"Output directory is not empty, refusing to overwrite: {OUTPUT_DIR}")

# Pin the source to the current dataset commit and record it
revision = HfApi().dataset_info(SOURCE_DATASET).sha
started = datetime.now(timezone.utc).isoformat(timespec="seconds")

# Load in streaming mode (low memory)
print(f"Loading {SOURCE_DATASET} at revision {revision} in streaming mode...")
ds = load_dataset(
    SOURCE_DATASET,
    split="train",          # the only split; configs: default, selected_accepted, selected_incorrect
    revision=revision,
    streaming=True
)

python_ds = ds.filter(lambda x: x["programmingLanguage"] in LANGUAGES)

# Write in batches to keep memory low
BATCH_SIZE = 10_000
batch = []
file_idx = 0
count = 0
by_language = Counter()

print(f"Filtering and saving submissions in {sorted(LANGUAGES)}...")
for example in tqdm(python_ds, desc="Processing"):
    batch.append(example)
    count += 1
    by_language[example["programmingLanguage"]] += 1

    if len(batch) >= BATCH_SIZE:
        df = pd.DataFrame(batch)
        out_path = os.path.join(OUTPUT_DIR, f"train-{file_idx:05d}.parquet")
        df.to_parquet(out_path, index=False)
        print(f"Saved {len(batch)} rows → {out_path}")
        batch = []
        file_idx += 1

# Write any remaining examples
if batch:
    df = pd.DataFrame(batch)
    out_path = os.path.join(OUTPUT_DIR, f"train-{file_idx:05d}.parquet")
    df.to_parquet(out_path, index=False)
    print(f"Saved {len(batch)} rows → {out_path}")

manifest = {
    "started_utc": started,
    "finished_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "script": "scripts/ingest_codeforces_submissions.py",
    "source_dataset": SOURCE_DATASET,
    "source_config": "default",
    "source_split": "train",
    "source_revision": revision,
    "languages": sorted(LANGUAGES),
    "submissions": count,
    "submissions_by_language": dict(by_language),
}
with open(os.path.join(OUTPUT_DIR, "manifest.json"), "w") as f:
    json.dump(manifest, f, indent=2)

print(f"\nDone. Total submissions saved: {count} {dict(by_language)}")
print(f"Files written to: {OUTPUT_DIR}/")
