"""Replace starters that fail the source-language policy (DECISIONS.md, option A).

Three steps per split (Train and Test; Dev only after all student pilots):

1. ``select_starters.py --split S --check --problems P...`` re-runs selection
   for the affected problems with the same seed. Ineligible sources are now
   skipped, so the order of the remaining candidates is unchanged.
2. This script merges: in each affected problem, every starter that was
   already eligible keeps its row (and its verification) in the same order;
   the gaps are filled with the first new starters of the re-selection. All
   rows then get their ``source_language`` label.
3. ``reverify_starters.py --split S --only-new`` checks the replacements in
   the hardened container.

    uv run --no-sync python scripts/replace_ineligible_starters.py --split train --affected
    uv run --no-sync python scripts/replace_ineligible_starters.py --split train --check-dir outputs/starter_check/TS
"""

import argparse
import json
import os
import shutil
import sys
import time

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.data.language_policy import POLICY_VERSION, language_label  # noqa: E402
from tagent.data.source_language import RULES_VERSION  # noqa: E402

DATA = os.path.join(PROJECT_ROOT, "data", "splits", "codeforces")
QUOTA = {"train": 5, "dev": 2, "test": 5}


def read(path):
    with open(path, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def merge(old_rows, new_rows, quota):
    """Rows per problem: old eligible rows first (order kept), then new starters, up to quota.

    Returns (rows, replaced, added) with ranks renumbered per problem.
    """
    by_problem, order = {}, []
    for row in old_rows:
        if row["problem_id"] not in by_problem:
            order.append(row["problem_id"])
        by_problem.setdefault(row["problem_id"], []).append(row)
    fresh = {}
    for row in new_rows:
        fresh.setdefault(row["problem_id"], []).append(row)
    rows, replaced, added = [], [], []
    for problem_id in order:
        current = by_problem[problem_id]
        kept = [r for r in current if language_label(r["source"])["status"] == "eligible"]
        replaced += [{"problem_id": problem_id, "submission_id": r["submission_id"], "rank": r["rank"],
                      **{k: language_label(r["source"])[k] for k in ("classification", "status")}}
                     for r in current if r not in kept]
        if len(kept) < len(current):
            held = {str(r["submission_id"]) for r in kept}
            for candidate in fresh.get(problem_id, []):
                if len(kept) >= quota:
                    break
                if str(candidate["submission_id"]) not in held:
                    candidate = {k: v for k, v in candidate.items() if k != "rank"}
                    kept.append(candidate)
                    added.append({"problem_id": problem_id, "submission_id": candidate["submission_id"]})
        for rank, row in enumerate(kept, start=1):
            rows.append({**row, "rank": rank, "source_language": language_label(row["source"])})
    return rows, replaced, added


def short_after(old_rows, rows):
    """Problems that ended with fewer starters than before."""
    count = lambda rs: {pid: sum(r["problem_id"] == pid for r in rs) for pid in {r["problem_id"] for r in rs}}
    before, after = count(old_rows), count(rows)
    return sorted(pid for pid, n in before.items() if after.get(pid, 0) < n)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--split", required=True, choices=sorted(QUOTA))
    parser.add_argument("--affected", action="store_true", help="only print the affected problem IDs")
    parser.add_argument("--check-dir", help="outputs/starter_check/TS written by select_starters.py --check")
    args = parser.parse_args()
    path = os.path.join(DATA, f"starters_{args.split}.jsonl")
    old = read(path)
    affected = sorted({r["problem_id"] for r in old if language_label(r["source"])["status"] != "eligible"})
    if args.affected or not args.check_dir:
        print(" ".join(affected))
        return
    new = read(os.path.join(args.check_dir, f"starters_{args.split}.jsonl"))
    missing = sorted(set(affected) - {r["problem_id"] for r in new})
    if missing:
        print(f"warning: the re-selection has no starters for {missing}")
    rows, replaced, added = merge(old, [r for r in new if r["problem_id"] in set(affected)], QUOTA[args.split])
    os.makedirs(os.path.join(PROJECT_ROOT, "outputs", "superseded"), exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    shutil.copy(path, os.path.join(PROJECT_ROOT, "outputs", "superseded", f"starters_{args.split}_before_language_{stamp}.jsonl"))
    with open(path, "w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    manifest_path = os.path.join(DATA, f"starters_{args.split}_manifest.json")
    with open(manifest_path, encoding="utf-8") as handle:
        manifest = json.load(handle)
    manifest["language_replacement"] = {
        "at": stamp, "rules_version": RULES_VERSION, "policy_version": POLICY_VERSION, "policy": "eligible only (strict)",
        "check_dir": os.path.relpath(args.check_dir, PROJECT_ROOT), "replaced": replaced, "added": added,
        "problems_short_after": short_after(old, rows),
    }
    manifest["starters_kept"] = len(rows)
    with open(manifest_path, "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2)
        handle.write("\n")
    print(json.dumps({"starters": len(rows), "replaced": len(replaced), "added": len(added),
                      "problems_short_after": manifest["language_replacement"]["problems_short_after"]}, indent=2))
    print(f"next: uv run --no-sync python scripts/reverify_starters.py --split {args.split} --only-new")


if __name__ == "__main__":
    main()
