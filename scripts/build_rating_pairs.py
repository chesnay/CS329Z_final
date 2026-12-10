"""Build blinded rating pairs from two runs' round-1 feedback (RQ3; TEST_PLAN.md E11).

Each source is RUN_DIR:CONDITION or RUN_DIR:CONDITION:LABEL (a label lets two
runs of one condition be compared). For RQ3 on Test: the A1-1 run and the A1-2(a)
run. Writes pairs.jsonl and a report of what was skipped.

    uv run --no-sync python scripts/build_rating_pairs.py \\
        --left outputs/runs/TEST_A1_1:A1-1 --right outputs/runs/TEST_A1_2:A1-2 \\
        --n 40 --out outputs/human_ratings/rq3_v1
"""

import argparse
import json
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.data.clean_codeforces import load_problem  # noqa: E402
from tagent.rating.pairs import build_pairs  # noqa: E402


def source(text):
    run, *rest = text.split(":")
    return (os.path.join(run, "trace.jsonl"), *rest)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--left", required=True, type=source)
    parser.add_argument("--right", required=True, type=source)
    parser.add_argument("--n", type=int, default=40)
    parser.add_argument("--seed", type=int, default=20261201)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    if os.path.exists(os.path.join(args.out, "pairs.jsonl")):
        raise SystemExit(f"{args.out}/pairs.jsonl exists; pairs are written once")
    pairs, skipped = build_pairs(args.left, args.right, load_problem, n=args.n, seed=args.seed)
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "pairs.jsonl"), "w", encoding="utf-8") as handle:
        for pair in pairs:
            handle.write(json.dumps(pair, ensure_ascii=False) + "\n")
    report = {"left": args.left, "right": args.right, "seed": args.seed, "pairs": len(pairs), "skipped": skipped}
    with open(os.path.join(args.out, "pairs_report.json"), "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
