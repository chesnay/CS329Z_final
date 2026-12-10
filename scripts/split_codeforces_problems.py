"""Split the Codeforces subset into Train, Dev, and Test problems.

Reads data/interim/codeforces_official_subset/problems.parquet and writes
train.txt, dev.txt, and test.txt (one problem ID per line, in contest order)
and manifest.json to data/splits/codeforces/. Submissions are not split
separately: a submission belongs to the split of its problem.

The split follows TEST_PLAN.md Section 3.2 (decided 2026-10-14, DECISIONS.md):

- Grouped: all problems of one contest go to the same split, so problems
  sharing a round's authors, setting, or an easy/hard pair (such as 690/A1
  and 690/A2) cannot fall on both sides. Problems linked by an alias are
  grouped with the alias's contest as well.
- Stratified: groups are placed by rating band (the median rating of their
  problems), so Train, Dev, and Test have a similar difficulty mix.
- Proportions 60 / 20 / 20 of problems, met as closely as whole groups allow.
- Reproducible: the result depends only on the problem list and the seed,
  both recorded in the manifest.

Test problems must never be used for training or development.

Examples:
    uv run python scripts/split_codeforces_problems.py
    uv run python scripts/split_codeforces_problems.py --seed 7 --dry-run
"""

import argparse
import hashlib
import json
import os
import random
import statistics
from collections import Counter, defaultdict
from datetime import datetime, timezone

import pyarrow.parquet as pq

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUBSET_DIR = os.path.join(PROJECT_ROOT, "data", "interim", "codeforces_official_subset")
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "data", "splits", "codeforces")

SPLITS = ("train", "dev", "test")
PROPORTIONS = {"train": 0.6, "dev": 0.2, "test": 0.2}
DEFAULT_SEED = 20261014

# Rating bands used for stratification; "unrated" holds groups with no rating
BANDS = [(0, 1199, "800-1100"), (1200, 1599, "1200-1500"), (1600, 1999, "1600-1900"), (2000, 10_000, "2000+")]


def sort_key(problem_id):
    """Order by contest number, then index."""
    contest, index = problem_id.split("/", 1)
    return (int(contest), index)


def band_of(rating):
    if rating is None:
        return "unrated"
    for low, high, name in BANDS:
        if low <= rating <= high:
            return name
    raise ValueError(f"rating {rating} outside the bands")


def build_groups(problems):
    """Return a list of groups, each a sorted list of problem IDs.

    A group is a contest, merged with any contest one of its problems names
    in its aliases (union-find over contest IDs).
    """
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        parent[find(a)] = find(b)

    for p in problems:
        contest = p["id"].split("/")[0]
        find(contest)
        for alias in p["aliases"] or []:
            union(contest, alias.split("/")[0])

    groups = defaultdict(list)
    for p in problems:
        groups[find(p["id"].split("/")[0])].append(p["id"])
    return [sorted(ids, key=sort_key) for ids in groups.values()]


def assign(groups, ratings, seed):
    """Return {problem id: split}.

    Within each rating band, groups are shuffled with the seed and each is
    given to the split furthest below its target share of that band's
    problems; ties go to the split listed first.
    """
    by_band = defaultdict(list)
    for group in groups:
        rated = [ratings[p] for p in group if ratings[p] is not None]
        by_band[band_of(statistics.median(rated) if rated else None)].append(group)

    rng = random.Random(seed)
    split_of = {}
    for band in sorted(by_band):
        band_groups = sorted(by_band[band], key=lambda g: sort_key(g[0]))
        rng.shuffle(band_groups)
        total = sum(len(g) for g in band_groups)
        filled = Counter()
        for group in band_groups:
            deficit = {s: PROPORTIONS[s] * total - filled[s] for s in SPLITS}
            chosen = max(SPLITS, key=lambda s: deficit[s])
            filled[chosen] += len(group)
            for problem_id in group:
                split_of[problem_id] = chosen
    return split_of


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help=f"random seed (default {DEFAULT_SEED})")
    parser.add_argument("--dry-run", action="store_true", help="print the split sizes without writing files")
    return parser.parse_args()


def main():
    args = parse_args()
    problems_path = os.path.join(SUBSET_DIR, "problems.parquet")
    ids_path = os.path.join(SUBSET_DIR, "problem_ids.txt")
    if not os.path.isfile(problems_path):
        raise SystemExit(f"No subset at {problems_path}. Run scripts/filter_codeforces_official_subset.py first.")
    if not args.dry_run and os.path.isdir(OUTPUT_DIR) and os.listdir(OUTPUT_DIR):
        raise SystemExit(f"Output directory is not empty, refusing to overwrite: {OUTPUT_DIR}")

    problems = pq.read_table(problems_path, columns=["id", "aliases", "rating", "contest_start_year"]).to_pylist()
    ratings = {p["id"]: p["rating"] for p in problems}
    years = {p["id"]: p["contest_start_year"] for p in problems}
    groups = build_groups(problems)
    split_of = assign(groups, ratings, args.seed)

    members = {s: sorted((p for p, x in split_of.items() if x == s), key=sort_key) for s in SPLITS}
    contests = {s: {p.split("/")[0] for p in members[s]} for s in SPLITS}
    assert sum(len(m) for m in members.values()) == len(problems)
    assert all(not (contests[a] & contests[b]) for a in SPLITS for b in SPLITS if a < b), "a contest spans two splits"

    summary = {}
    for s in SPLITS:
        rated = [ratings[p] for p in members[s] if ratings[p] is not None]
        summary[s] = {
            "problems": len(members[s]),
            "share": round(len(members[s]) / len(problems), 3),
            "contests": len(contests[s]),
            "rating_median": statistics.median(rated),
            "problems_by_rating_band": dict(sorted(Counter(band_of(ratings[p]) for p in members[s]).items())),
            "contest_year_median": statistics.median(years[p] for p in members[s]),
        }

    print(f"{len(problems)} problems in {len(groups)} groups, seed {args.seed}")
    for s in SPLITS:
        x = summary[s]
        print(f"{s:5}  {x['problems']:4} problems ({x['share']:.1%})  {x['contests']:3} contests  "
              f"median rating {x['rating_median']:g}  bands {x['problems_by_rating_band']}")
    if args.dry_run:
        return

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    for s in SPLITS:
        with open(os.path.join(OUTPUT_DIR, f"{s}.txt"), "w") as f:
            f.writelines(p + "\n" for p in members[s])
    with open(ids_path, "rb") as f:
        ids_sha256 = hashlib.sha256(f.read()).hexdigest()
    with open(os.path.join(SUBSET_DIR, "manifest.json")) as f:
        subset = json.load(f)
    manifest = {
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "script": "scripts/split_codeforces_problems.py",
        "input": os.path.relpath(problems_path, PROJECT_ROOT),
        "input_problem_ids_sha256": ids_sha256,
        "input_subset_created_utc": subset.get("created_utc"),
        "seed": args.seed,
        "proportions": PROPORTIONS,
        "grouping": "contest, merged with contests named in aliases",
        "stratification": "rating band of the group's median rating: " + ", ".join(n for _, _, n in BANDS) + ", unrated",
        "problems": len(problems),
        "groups": len(groups),
        "largest_group": max(len(g) for g in groups),
        "splits": summary,
    }
    with open(os.path.join(OUTPUT_DIR, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"Wrote train.txt, dev.txt, test.txt, manifest.json → {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
