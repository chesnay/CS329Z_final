"""Print the details of one or more Codeforces problems.

Reads the Codeforces subset in use,
data/interim/codeforces_official_subset/problems.parquet (written by
scripts/filter_codeforces_official_subset.py). With --raw it reads the full
local copy of open-r1/codeforces written by
scripts/ingest_codeforces_problems.py instead, for problems outside the
subset. A problem ID listed only as an alias of another problem resolves to
that problem.

Examples:
    uv run python scripts/show_codeforces_problem.py 4/A
    uv run python scripts/show_codeforces_problem.py 4/A 3/C --tests --editorial
    uv run python scripts/show_codeforces_problem.py 755/D --raw
"""

import argparse
import os
import sys

import pyarrow.parquet as pq

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.data.statement_math import restore_statement_math
SUBSET_PATH = os.path.join(PROJECT_ROOT, "data", "interim", "codeforces_official_subset", "problems.parquet")
RAW_DIR = os.path.join(PROJECT_ROOT, "data", "raw", "open-r1_codeforces", "data")


def problem_files(raw=False):
    """Return [(publisher split, path)] for the problem Parquet files.

    The subset is one file that does not record the publisher split, so its
    split is None.
    """
    if not raw:
        if not os.path.isfile(SUBSET_PATH):
            raise SystemExit(f"No subset; run scripts/filter_codeforces_official_subset.py first ({SUBSET_PATH})")
        return [(None, SUBSET_PATH)]
    if not os.path.isdir(RAW_DIR):
        raise SystemExit(f"No local problem data; run scripts/ingest_codeforces_problems.py first ({RAW_DIR})")
    return [
        (name.split("-")[0], os.path.join(RAW_DIR, name))
        for name in sorted(os.listdir(RAW_DIR))
        if name.endswith(".parquet")
    ]


def load_problems(problem_ids, columns=None, raw=False):
    """Return {requested id: problem dict, with an added "split" key}.

    Reads the subset, or the full raw copy when raw is true. Requested IDs
    that are neither a problem ID nor an alias are omitted.
    """
    files = problem_files(raw)
    canonical = {}
    for _, path in files:
        for row in pq.read_table(path, columns=["id", "aliases"]).to_pylist():
            canonical[row["id"]] = row["id"]
            for alias in row["aliases"] or []:
                canonical.setdefault(alias, row["id"])

    wanted = {canonical[p] for p in problem_ids if p in canonical}
    if columns is not None and "id" not in columns:
        columns = ["id"] + list(columns)
    found = {}
    for split, path in files:
        table = pq.read_table(path, columns=columns, filters=[("id", "in", sorted(wanted))]) if wanted else None
        for row in (table.to_pylist() if table is not None else []):
            row["split"] = split
            found[row["id"]] = row
    return {p: found[canonical[p]] for p in problem_ids if p in canonical and canonical[p] in found}


def print_block(title, text):
    print(f"\n--- {title} ---")
    print(text.strip() if text else "(none)")


def print_tests(title, tests, limit):
    print(f"\n--- {title} ({len(tests or [])}) ---")
    for i, test in enumerate((tests or [])[:limit], start=1):
        print(f"[{i}] input:\n{test['input'].rstrip()}\n[{i}] output:\n{test['output'].rstrip()}")
    if tests and len(tests) > limit:
        print(f"... ({len(tests) - limit} more)")


def print_problem(requested_id, p, args):
    alias_note = f" (alias of {p['id']})" if requested_id != p["id"] else ""
    print(f"===== {requested_id}{alias_note}: {p['title']} =====")
    print(f"contest      {p['contest_name']} ({p['contest_type']}, {p['contest_start_year']})")
    print(f"limits       {p['time_limit']} s, {p['memory_limit']} MB, input mode {p['input_mode']}")
    print(f"rating       {p['rating']}")
    print(f"tags         {', '.join(p['tags'] or [])}")
    split = f"{p['split']} (publisher split)" if p["split"] else "publisher split not stored in the subset (use --raw)"
    print(f"split        {split}")
    print(f"aliases      {', '.join(p['aliases'] or []) or '(none)'}")
    print(f"tests        {len(p['examples'] or [])} examples, {len(p['official_tests'] or [])} official "
          f"(complete: {p['official_tests_complete']}), testset_size {p['testset_size']}, "
          f"{p['generated_tests']} generated")
    print(f"executable   {p['executable']}   checker: {'yes' if p['generated_checker'] else 'no'}   "
          f"editorial: {'yes' if p['editorial'] else 'no'}")

    print_block("Description", restore_statement_math(p["description"] or ""))
    print_block("Input format", restore_statement_math(p["input_format"] or ""))
    print_block("Output format", restore_statement_math(p["output_format"] or ""))
    if p["interaction_format"]:
        print_block("Interaction format", restore_statement_math(p["interaction_format"]))
    print_tests("Examples", p["examples"], limit=len(p["examples"] or []))
    if p["note"]:
        print_block("Note", restore_statement_math(p["note"]))
    if args.tests:
        print_tests("Official tests", p["official_tests"], limit=args.max_tests)
    if args.editorial:
        print_block("Editorial", p["editorial"])
    if args.checker:
        print_block("Generated checker", p["generated_checker"])
    print()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("problem_ids", nargs="+", help="problem IDs such as 400/A")
    parser.add_argument("--tests", action="store_true", help="also print official tests")
    parser.add_argument("--max-tests", type=int, default=5, help="official tests to print (default 5)")
    parser.add_argument("--editorial", action="store_true", help="also print the editorial")
    parser.add_argument("--checker", action="store_true", help="also print the generated checker")
    parser.add_argument("--raw", action="store_true",
                        help="read the full raw copy of open-r1/codeforces instead of the subset in use")
    args = parser.parse_args()

    problems = load_problems(args.problem_ids, raw=args.raw)
    where = "open-r1/codeforces" if args.raw else "the subset in use (try --raw)"
    for problem_id in args.problem_ids:
        if problem_id in problems:
            print_problem(problem_id, problems[problem_id], args)
        else:
            print(f"===== {problem_id}: not found in {where} =====\n")


if __name__ == "__main__":
    main()
