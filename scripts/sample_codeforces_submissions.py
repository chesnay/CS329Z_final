"""Print a random sample of the filtered Codeforces submissions.

Reads data/interim/codeforces_official_subset/submissions.parquet, the
submissions of the Codeforces subset in use (written by
scripts/filter_codeforces_official_subset.py); --input takes another file.
The sample is reproducible for a given seed.

Examples:
    uv run python scripts/sample_codeforces_submissions.py
    uv run python scripts/sample_codeforces_submissions.py -n 3 --seed 7 --verdict WRONG_ANSWER
    uv run python scripts/sample_codeforces_submissions.py --with-problem
    uv run python scripts/sample_codeforces_submissions.py --problem 4/A --verdict OK -n 1
"""

import argparse
import os
import random

import pyarrow.compute as pc
import pyarrow.parquet as pq

from show_codeforces_problem import load_problems

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_INPUT = os.path.join(
    PROJECT_ROOT, "data", "interim", "codeforces_official_subset", "submissions.parquet"
)


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("-n", "--num", type=int, default=10, help="number of entries (default 10)")
    parser.add_argument("--seed", type=int, default=0, help="random seed (default 0)")
    parser.add_argument("--verdict", help="only sample this verdict, e.g. OK or WRONG_ANSWER")
    parser.add_argument("--problem", help="only sample submissions to this problem ID, e.g. 4/A")
    parser.add_argument("--max-source-lines", type=int, default=30,
                        help="truncate source code after this many lines (default 30, 0 = no limit)")
    parser.add_argument("--input", default=DEFAULT_INPUT, help="Parquet file to sample")
    parser.add_argument("--with-problem", action="store_true",
                        help="also print each problem's title, rating, and tags (see show_codeforces_problem.py)")
    return parser.parse_args()


def main():
    args = parse_args()
    table = pq.read_table(args.input)
    if args.verdict:
        table = table.filter(pc.equal(table["verdict"], args.verdict))
    if args.problem:
        table = table.filter(pc.equal(table["problem_id"], args.problem))
    if table.num_rows == 0:
        raise SystemExit("No entries match; nothing to sample.")

    num = min(args.num, table.num_rows)
    indices = sorted(random.Random(args.seed).sample(range(table.num_rows), num))
    sample = table.take(indices).to_pylist()
    problems = {}
    if args.with_problem:
        problems = load_problems(
            sorted({row["problem_id"] for row in sample}), columns=["title", "rating", "tags"]
        )

    print(f"{num} of {table.num_rows} entries from {os.path.relpath(args.input, PROJECT_ROOT)} (seed {args.seed})\n")
    for i, row in enumerate(sample, start=1):
        print(f"===== {i}/{num}  problem {row['problem_id']}  submission {row['submission_id']} =====")
        for key, value in row.items():
            if key != "source":
                print(f"  {key:20} {value}")
        if args.with_problem:
            problem = problems.get(row["problem_id"])
            if problem is None:
                print(f"  {'problem':20} (not in the subset in use; see show_codeforces_problem.py --raw)")
            else:
                print(f"  {'problem title':20} {problem['title']}")
                print(f"  {'problem rating':20} {problem['rating']}")
                print(f"  {'problem tags':20} {', '.join(problem['tags'] or [])}")

        lines = row["source"].splitlines()
        limit = args.max_source_lines or len(lines)
        print("  source:")
        for line in lines[:limit]:
            print(f"    | {line}")
        if len(lines) > limit:
            print(f"    | ... ({len(lines) - limit} more lines)")
        print()


if __name__ == "__main__":
    main()
