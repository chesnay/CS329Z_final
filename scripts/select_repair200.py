"""Choose the 200 train problems for the small-model repair experiment.

Reads the failed-submission cases and the official-subset problem table.
Writes data/splits/codeforces/repair200.jsonl (one starter submission per
problem) and repair200_manifest.json. Dev and test are not read.

The draw is deterministic. There is no random seed: order comes from the
rating band, the verdict slice, tag frequency, and the problem id. Running
this script again reproduces the same 200 rows.

Rules, and the reason for each quota, are in
docs/plans/SMALL_LLM_CODEFIX_TESTING_STRATEGY.md, Appendix I.

Example:
    uv run python scripts/select_repair200.py
"""

import json
import os
from collections import Counter, defaultdict

import pyarrow.parquet as pq

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASES_PATH = os.path.join(PROJECT_ROOT, "data", "example_code", "cases", "train.jsonl")
PROBLEMS_PATH = os.path.join(
    PROJECT_ROOT, "data", "interim", "codeforces_official_subset", "problems.parquet"
)
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "data", "splits", "codeforces")
JSONL_NAME = "repair200.jsonl"
MANIFEST_NAME = "repair200_manifest.json"

# Same cuts as scripts/split_codeforces_problems.py. 2000+ and unrated are
# left out: a 0.5B-3B model scores zero on the hard band in both conditions.
BANDS = [(0, 1199, "800-1100"), (1200, 1599, "1200-1500"), (1600, 1999, "1600-1900")]
KEPT_BANDS = [name for _, _, name in BANDS]

# Filled in this order so the smaller syntax and crash slices are reserved
# before the much larger wrong-answer pool. Inside a slice, the smaller
# rating bands are filled first.
SLICES = ("COMPILATION_ERROR", "RUNTIME_ERROR", "WRONG_ANSWER")
QUOTAS = {
    "COMPILATION_ERROR": {"1600-1900": 8, "1200-1500": 12, "800-1100": 10},
    "RUNTIME_ERROR": {"1600-1900": 8, "1200-1500": 12, "800-1100": 10},
    "WRONG_ANSWER": {"1600-1900": 40, "1200-1500": 60, "800-1100": 40},
}
CONTEST_CAP = 2
ROLE = {
    "WRONG_ANSWER": "wrong_answer",
    "RUNTIME_ERROR": "runtime_error",
    "COMPILATION_ERROR": "compilation_error",
}


def band_of(rating):
    if rating is None:
        return "unrated"
    for low, high, name in BANDS:
        if low <= rating <= high:
            return name
    if rating >= 2000:
        return "2000+"
    return "unrated"


def sort_key(problem_id):
    contest, index = problem_id.split("/", 1)
    return (int(contest), index)


def better_starter(left, right):
    """Prefer more tests passed, then the shorter program, then the smaller id."""
    left_key = (-left["passed_test_count"], left["source_chars"], int(left["submission_id"]))
    right_key = (-right["passed_test_count"], right["source_chars"], int(right["submission_id"]))
    return left if left_key <= right_key else right


def rarest_tag(tags, frequency):
    names = list(tags) or ["(none)"]
    return min(names, key=lambda name: (frequency[name], name))


def load_starters():
    """One candidate starter per problem and verdict, from train cases only."""
    best = {}
    with open(CASES_PATH, encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            verdict = row["verdict"]
            if verdict not in SLICES:
                continue
            if verdict == "WRONG_ANSWER" and int(row["passed_test_count"]) < 1:
                continue
            candidate = {
                "problem_id": row["problem_id"],
                "submission_id": str(int(row["submission_id"])),
                "verdict": verdict,
                "passed_test_count": int(row["passed_test_count"]),
                "source_chars": len(row["source"]),
            }
            key = (row["problem_id"], verdict)
            current = best.get(key)
            best[key] = candidate if current is None else better_starter(current, candidate)
    return best


def load_problems(problem_ids):
    columns = ["id", "rating", "tags", "contest_id", "title"]
    table = pq.read_table(PROBLEMS_PATH, columns=columns)
    found = {}
    for problem in table.to_pylist():
        if problem["id"] in problem_ids:
            found[problem["id"]] = problem
    missing = problem_ids - set(found)
    if missing:
        raise SystemExit(f"Train cases name problems missing from the subset: {sorted(missing)[:5]}")
    return found


def select(starters, problems):
    pool_ids = set()
    for (problem_id, verdict), _starter in starters.items():
        if verdict in SLICES and band_of(problems[problem_id].get("rating")) in KEPT_BANDS:
            pool_ids.add(problem_id)
    frequency = Counter()
    for problem_id in pool_ids:
        tags = list(problems[problem_id].get("tags") or []) or ["(none)"]
        frequency.update(tags)

    selected = []
    chosen = set()
    contests = Counter()
    for verdict in SLICES:
        for band in QUOTAS[verdict]:
            need = QUOTAS[verdict][band]
            queues = defaultdict(list)
            for problem_id in pool_ids:
                if band_of(problems[problem_id].get("rating")) != band:
                    continue
                if (problem_id, verdict) not in starters:
                    continue
                tag = rarest_tag(problems[problem_id].get("tags"), frequency)
                queues[tag].append(problem_id)
            for tag in queues:
                queues[tag].sort(key=sort_key)
            tag_order = sorted(queues, key=lambda tag: (frequency[tag], tag))
            cursors = dict.fromkeys(tag_order, 0)
            taken = 0
            progressed = True
            while taken < need and progressed:
                progressed = False
                for tag in tag_order:
                    if taken >= need:
                        break
                    queue = queues[tag]
                    cursor = cursors[tag]
                    while cursor < len(queue):
                        problem_id = queue[cursor]
                        cursor += 1
                        contest = str(problems[problem_id].get("contest_id"))
                        if problem_id in chosen or contests[contest] >= CONTEST_CAP:
                            continue
                        cursors[tag] = cursor
                        chosen.add(problem_id)
                        contests[contest] += 1
                        starter = starters[(problem_id, verdict)]
                        problem = problems[problem_id]
                        selected.append({
                            "problem_id": problem_id,
                            "submission_id": starter["submission_id"],
                            "verdict": verdict,
                            "role": ROLE[verdict],
                            "passed_test_count": starter["passed_test_count"],
                            "source_chars": starter["source_chars"],
                            "rating": problem.get("rating"),
                            "rating_band": band,
                            "contest_id": str(problem.get("contest_id")),
                            "title": problem.get("title") or "",
                            "tags": list(problem.get("tags") or []),
                            "stratum_tag": tag,
                        })
                        taken += 1
                        progressed = True
                        break
                    else:
                        cursors[tag] = cursor
            if taken != need:
                raise SystemExit(
                    f"Could not fill {verdict} / {band}: took {taken} of {need}. "
                    "The contest cap or the train pool is short."
                )
    selected.sort(key=lambda row: sort_key(row["problem_id"]))
    return selected, frequency


def write_outputs(selected):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    jsonl_path = os.path.join(OUTPUT_DIR, JSONL_NAME)
    with open(jsonl_path, "w", encoding="utf-8") as handle:
        for row in selected:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    by_role = Counter(row["role"] for row in selected)
    by_band = Counter(row["rating_band"] for row in selected)
    by_cell = Counter((row["role"], row["rating_band"]) for row in selected)
    by_tag = Counter(tag for row in selected for tag in (row["tags"] or ["(none)"]))
    by_contest = Counter(row["contest_id"] for row in selected)
    manifest = {
        "script": "scripts/select_repair200.py",
        "cases": "data/example_code/cases/train.jsonl",
        "problems": "data/interim/codeforces_official_subset/problems.parquet",
        "split": "train",
        "draws_from": "usable train problems only; dev and test are not read",
        "random_seed": None,
        "order": "deterministic from verdict slice, rating band, rarest tag, and problem id",
        "contest_cap": CONTEST_CAP,
        "quotas": {
            ROLE[verdict]: bands for verdict, bands in QUOTAS.items()
        },
        "count": len(selected),
        "by_role": dict(by_role),
        "by_rating_band": dict(by_band),
        "by_role_and_band": {f"{role}|{band}": count for (role, band), count in sorted(by_cell.items())},
        "tags": dict(by_tag.most_common()),
        "contests": len(by_contest),
        "max_problems_in_one_contest": max(by_contest.values()),
        "file": f"data/splits/codeforces/{JSONL_NAME}",
    }
    manifest_path = os.path.join(OUTPUT_DIR, MANIFEST_NAME)
    with open(manifest_path, "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    return manifest


def main():
    starters = load_starters()
    problem_ids = {problem_id for problem_id, _verdict in starters}
    problems = load_problems(problem_ids)
    selected, _frequency = select(starters, problems)
    manifest = write_outputs(selected)
    print(json.dumps(manifest, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
