"""Aggregate per-condition outcomes and unchanged-code rates on Test, for figures.

Requested by Andrew on 2026-12-07 for the reproducible Matplotlib figures of
the final presentation and report. Descriptive only: it adds no new
contrast; the declared contrasts stay in outputs/analysis/test_v1 and
outputs/analysis/llama_test. Cohorts and letters are those of
scripts/results_by_split.py (Test split only).

For each student and condition, from the run traces:
  - outcomes: episodes, solved within R = 5, mean rounds (unsolved = 6),
    solved-by-round curve and per-round success (tagent.episode.outcomes.describe);
  - unchanged code: rounds whose program after the student call is identical
    to the program before it (the student returned its program unchanged),
    overall and by round number, plus the share of episodes with at least one
    such round.

Only finished runs (with summary.json) are included. A Test cohort with a
qualifier (for example "Test (replication)") is listed as "<student> (<qualifier>)". Output contains
aggregate numbers only: no problem text, programs or feedback.

    uv run --no-sync python scripts/figure_aggregates.py
"""

import json
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "scripts"))

from results_by_split import COHORTS, RUNS  # noqa: E402
from tagent.episode.outcomes import describe, outcomes  # noqa: E402

OUT = "outputs/analysis/figure_aggregates/results.json"
ROUND_LIMIT = 5


def load(run):
    """Episode and round records of one run."""
    episodes, rounds = [], []
    with open(os.path.join(RUNS, run, "trace.jsonl"), encoding="utf-8") as handle:
        for line in handle:
            if '"type": "episode"' in line:
                episodes.append(json.loads(line))
            elif '"type": "round"' in line:
                rounds.append(json.loads(line))
    return episodes, rounds


def unchanged(rounds, condition):
    """Rounds in which the student returned its program unchanged."""
    mine = [r for r in rounds if r["condition"] == condition]
    flags = [(r["episode_id"], r["round"], r.get("program_after") == r.get("program_before")) for r in mine]
    by_round = []
    for k in range(1, ROUND_LIMIT + 1):
        at_k = [f for _, rk, f in flags if rk == k]
        by_round.append({"round": k, "rounds": len(at_k), "unchanged": sum(at_k),
                         "share": sum(at_k) / len(at_k) if at_k else None})
    episodes = {e for e, _, _ in flags}
    with_any = {e for e, _, f in flags if f}
    return {"rounds": len(flags), "unchanged": sum(f for _, _, f in flags),
            "share": sum(f for _, _, f in flags) / len(flags) if flags else None,
            "by_round": by_round,
            "episodes_with_any_unchanged_share": len(with_any) / len(episodes) if episodes else None}


def main():
    cache, result = {}, {"note": __doc__.strip().splitlines()[0],
                         "letters": {"A": "A1-0 retry only", "B": "A1-1 no memory",
                                     "C": "A1-2 full PTEM, pool (a)", "D": "A1-R records only",
                                     "E": "A1-L lessons only", "P": "A1-P placebo",
                                     "C(b)": "A1-2 full PTEM, pool (b)"},
                         "round_limit": ROUND_LIMIT, "students": {}}
    for split, student, teacher, letters in COHORTS:
        if not split.startswith("Test"):
            continue
        rows = {}
        for letter, (run, condition) in letters.items():
            if not os.path.exists(os.path.join(RUNS, run, "summary.json")):
                print(f"skip {student} {letter}: {run} not finished")
                continue
            if run not in cache:
                episodes, rounds = load(run)
                cache[run] = (outcomes(episodes), rounds)
            eps, rounds = cache[run]
            rows[letter] = {"run": run, "condition": condition,
                            "outcomes": describe(eps[condition], ROUND_LIMIT),
                            "unchanged_code": unchanged(rounds, condition)}
        label = student if split == "Test" else f"{student} {split[len('Test '):]}"
        result["students"][label] = {"split": split, "teacher": teacher, "conditions": rows}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
    for student, block in result["students"].items():
        for letter, row in block["conditions"].items():
            o, u = row["outcomes"], row["unchanged_code"]
            print(f"{student:13} {letter:5} n={o['episodes']:4} solved={o['solved_within_r']:.3f} "
                  f"rounds={o['mean_rounds']:.2f} unchanged={u['share']:.3f} ({u['unchanged']}/{u['rounds']})")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
