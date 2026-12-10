"""Exploratory pool (b) analysis as declared in DECISIONS 2026-12-03 (row 114).

A1-2(b) (memory v1, pool b: all 3,053 records) vs A1-1 and vs A1-2(a), both
from Tier 1; paired by starter, solved within R = 5 and restricted mean rounds,
2,000 problem-clustered bootstrap resamples, no correction. Exploratory: run
after the primary results were known.

    uv run --no-sync python scripts/analyze_pool_b.py
"""

import argparse
import json
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.episode.outcomes import contrast, describe, outcomes  # noqa: E402


def read(path):
    with open(path, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tier1", default="outputs/runs/test_tier1")
    parser.add_argument("--pool-b", default="outputs/runs/test_tier3_pool_b")
    parser.add_argument("--starters", default="data/splits/codeforces/starters_test.jsonl")
    parser.add_argument("--out", default="outputs/analysis/test_tier3_pool_b")
    args = parser.parse_args()

    tier1 = outcomes(read(os.path.join(args.tier1, "trace.jsonl")))
    pool_b = outcomes(read(os.path.join(args.pool_b, "trace.jsonl")))["A1-2"]  # same label, other pool
    starters = {(s["problem_id"], s["submission_id"]) for s in read(args.starters)}
    manifest = json.load(open(os.path.join(args.pool_b, "manifest.json"), encoding="utf-8"))
    if manifest["settings"]["pool"] != "b":
        raise SystemExit("run is not pool (b)")
    if set(pool_b) != starters:
        raise SystemExit(f"pool (b) has {len(pool_b)} episodes, {len(starters - set(pool_b))} starters missing")
    cost = json.load(open(os.path.join(args.pool_b, "summary.json"), encoding="utf-8"))["by_condition"]["A1-2"]["cost_usd"]

    result = {
        "status": "exploratory (declared 2026-12-03 before the run, after primary results were known)",
        "runs": [args.tier1, args.pool_b], "pool_b_manifest_pool": manifest["settings"]["pool"],
        "conditions": {"A1-1": describe(tier1["A1-1"]), "A1-2(a)": describe(tier1["A1-2"]),
                       "A1-2(b)": {**describe(pool_b), "cost_usd": cost}},
        "A1-2(b)_minus_A1-1": {m: contrast(tier1["A1-1"], pool_b, m) for m in ("solved", "rounds")},
        "A1-2(b)_minus_A1-2(a)": {m: contrast(tier1["A1-2"], pool_b, m) for m in ("solved", "rounds")},
    }
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "results.json"), "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
