"""Print the number of problems and submissions per problem for Codeforces.

Reads data/interim/codeforces_official_subset/submissions.parquet, the
submissions of the Codeforces subset in use (written by
scripts/filter_codeforces_official_subset.py), by default. --input takes
another Parquet file or a folder of them, such as the raw submissions.

Besides the average number of submissions per problem it prints the median,
minimum, and maximum, because a few problems have far more submissions than
most. Submissions are also split into accepted (verdict OK) and not accepted.

Examples:
    uv run python scripts/summarize_codeforces_submissions.py
    uv run python scripts/summarize_codeforces_submissions.py --input data/raw/open-r1_codeforces-submissions
    uv run python scripts/summarize_codeforces_submissions.py --verdict WRONG_ANSWER
"""

import argparse
import os
import statistics

import pyarrow.compute as pc
import pyarrow.dataset as pds

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_INPUT = os.path.join(
    PROJECT_ROOT, "data", "interim", "codeforces_official_subset", "submissions.parquet"
)


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--input", default=DEFAULT_INPUT, help="Parquet file or folder of Parquet files")
    parser.add_argument("--verdict", help="only count this verdict, e.g. OK or WRONG_ANSWER")
    return parser.parse_args()


def per_problem_counts(table):
    """Return {problem id: number of submissions}."""
    counts = table.group_by("problem_id").aggregate([("problem_id", "count")])
    return dict(zip(counts["problem_id"].to_pylist(), counts["problem_id_count"].to_pylist()))


def describe(label, counts, num_problems):
    """Print one line of statistics; problems with no submission count as 0."""
    values = list(counts.values()) + [0] * (num_problems - len(counts))
    print(f"{label:28} {sum(values):>9,} {statistics.mean(values):>9.1f} {statistics.median(values):>7g} "
          f"{min(values):>5,} {max(values):>7,}")


def main():
    args = parse_args()
    if os.path.isdir(args.input):
        files = sorted(os.path.join(args.input, n) for n in os.listdir(args.input) if n.endswith(".parquet"))
    else:
        files = [args.input]
    if not files or not all(os.path.isfile(f) for f in files):
        raise SystemExit(f"No Parquet input at {args.input}")

    table = pds.dataset(files, format="parquet").to_table(columns=["problem_id", "verdict"])
    if args.verdict:
        table = table.filter(pc.equal(table["verdict"], args.verdict))
    if table.num_rows == 0:
        raise SystemExit("No submissions match.")

    counts = per_problem_counts(table)
    accepted = per_problem_counts(table.filter(pc.equal(table["verdict"], "OK")))
    rejected = per_problem_counts(table.filter(pc.not_equal(table["verdict"], "OK")))
    num_problems = len(counts)

    source = os.path.relpath(args.input, PROJECT_ROOT)
    print(f"Source:      {source}" + (f" (verdict {args.verdict})" if args.verdict else ""))
    print(f"Problems:    {num_problems:,}")
    print(f"Submissions: {table.num_rows:,}\n")
    print(f"{'Submissions per problem':28} {'total':>9} {'average':>9} {'median':>7} {'min':>5} {'max':>7}")
    describe("all", counts, num_problems)
    describe("accepted (OK)", accepted, num_problems)
    describe("not accepted", rejected, num_problems)
    print(f"\nProblems with at least one accepted submission:     {len(accepted):,}")
    print(f"Problems with at least one not-accepted submission: {len(rejected):,}")


if __name__ == "__main__":
    main()
