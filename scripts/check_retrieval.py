"""Read diagnosis-based retrieval on a memory draft (W8; D6 part 4 as revised).

For a sample of records, shows the 3 records retrieved for it from other
problems, as if its diagnosis were the current case's. Run after the memory
draft, before freezing, to judge whether matches are sensible and whether k
stays 3. Uses only memory contents, no outcomes of Dev or Test.

    uv run --no-sync python scripts/check_retrieval.py --name v1 --sample 10
"""

import argparse
import json
import os
import random
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.memory.records import Record, pools  # noqa: E402
from tagent.memory.retrieval import record_index, retrieve_records  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--name", required=True, help="draft under outputs/memory_drafts/")
    parser.add_argument("--pool", default="a", choices=["a", "b"])
    parser.add_argument("--sample", type=int, default=10)
    parser.add_argument("--seed", type=int, default=20261130)
    args = parser.parse_args()
    path = os.path.join(PROJECT_ROOT, "outputs", "memory_drafts", args.name, "records.jsonl")
    records = [Record.from_dict(json.loads(line)) for line in open(path, encoding="utf-8") if line.strip()]
    pool = pools(records)[args.pool]
    index = record_index(pool)
    queries = [r for r in records if r.diagnosis]
    random.Random(args.seed).shuffle(queries)
    for query in queries[: args.sample]:
        print(f"\n[{query.problem_id}] {query.failure_kind}: {query.diagnosis}")
        chosen = retrieve_records(index, pool, {"id": query.problem_id}, query.record_id, query.failure_kind, query.diagnosis)
        for rank, record in enumerate(chosen, start=1):
            print(f"  {rank}. [{record.problem_id}] {record.failure_kind}: {record.diagnosis or record.feedback}")


if __name__ == "__main__":
    main()
