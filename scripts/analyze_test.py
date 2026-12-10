"""Test analysis as declared in D10 (DECISIONS 2026-12-01 04:56, 09:05, 10:20, 10:25; 2026-12-02).

Primary (confirmatory): A1-2(a) vs A1-1, paired by starter, co-primary
solved within R = 5 and restricted mean rounds to pass (horizon 6), Holm over
the two, 10,000 problem-clustered bootstrap resamples. Everything else is
secondary or descriptive (2,000 resamples, no correction).

    uv run --no-sync python scripts/analyze_test.py \\
        --run outputs/runs/test_tier1 --run outputs/runs/test_tier2 --out outputs/analysis/test_v1
"""

import argparse
import json
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.data.clean_codeforces import load_problem  # noqa: E402
from tagent.episode import regressions  # noqa: E402
from tagent.episode.outcomes import contrast, describe, gee_solved, outcomes  # noqa: E402
from tagent.memory.retrieval import select_lessons  # noqa: E402
from tagent.memory.snapshot import load_snapshot  # noqa: E402
from tagent.stats import holm  # noqa: E402

PRIMARY_RESAMPLES = 10_000
SECONDARY = [  # (left, right, question)
    ("A1-0", "A1-1", "teacher effect"),
    ("A1-1", "A1-R", "RQ2: records only vs no memory"),
    ("A1-1", "A1-L", "RQ2: lessons only vs no memory"),
    ("A1-R", "A1-2", "RQ2: adding lessons to records"),
    ("A1-L", "A1-2", "RQ2: adding records to lessons"),
    ("A1-P", "A1-2", "relevance: placebo vs retrieved memory"),
    ("A1-1", "A1-P", "placebo vs no memory"),
]


def read(path):
    with open(path, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run", action="append", required=True)
    parser.add_argument("--starters", default="data/splits/codeforces/starters_test.jsonl")
    parser.add_argument("--snapshot", default="data/memory/v1")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    trace = [r for run in args.run for r in read(os.path.join(run, "trace.jsonl"))]
    starters = {(s["problem_id"], s["submission_id"]): s for s in read(args.starters)}
    out = outcomes(trace)
    for condition, episodes in out.items():
        missing = set(starters) - set(episodes)
        if missing:
            raise SystemExit(f"{condition} lacks {len(missing)} starters, for example {sorted(missing)[:2]}")

    # Declared lesson-coverage subgroup: at least one approved lesson in round 1,
    # fixed by the problem's tags and the starter's failure kind.
    lessons = list(load_snapshot(args.snapshot).lessons)
    covered = {k for k, s in starters.items()
               if select_lessons(lessons, load_problem(k[0]).get("tags") or [], s["failure_kind"])}
    genuine = {k for k, s in starters.items() if (s.get("attempt_label") or {}).get("verdict") == "genuine"}

    a, b = out["A1-1"], out["A1-2"]
    primary = {m: contrast(a, b, m, n=PRIMARY_RESAMPLES) for m in ("solved", "rounds")}
    adjusted = holm({m: primary[m]["p"] for m in primary})
    for m in primary:
        primary[m]["p_holm"] = adjusted[m]

    starter_passed = {k: s["round1_result"]["tests_passed"] for k, s in starters.items()}
    per_episode = regressions.episode_regressions(trace, starter_passed, list(out))
    costs = {}
    for run in args.run:
        costs.update({c: v["cost_usd"] for c, v in json.load(open(os.path.join(run, "summary.json")))["by_condition"].items()})

    result = {
        "runs": args.run, "snapshot": args.snapshot, "starters": len(starters),
        "conditions": {c: {**describe(e), "cost_usd": costs.get(c)} for c, e in sorted(out.items())},
        "primary_A1-2_minus_A1-1": primary,
        "secondary": [{"left": l, "right": r, "question": q,
                       "solved": contrast(out[l], out[r], "solved"), "rounds": contrast(out[l], out[r], "rounds")}
                      for l, r, q in SECONDARY if l in out and r in out],
        "lesson_coverage_subgroup": {
            "starters": len(covered), "uncovered": len(starters) - len(covered),
            "A1-2_minus_A1-1": {m: contrast(a, b, m, keys=covered) for m in ("solved", "rounds")},
            "A1-L_minus_A1-1": ({m: contrast(a, out["A1-L"], m, keys=covered) for m in ("solved", "rounds")}
                                if "A1-L" in out else None),
            "uncovered_A1-2_minus_A1-1": {m: contrast(a, b, m, keys=set(starters) - covered)
                                          for m in ("solved", "rounds")},
        },
        "sensitivity_genuine_starters_only": {
            "starters": len(genuine), "A1-2_minus_A1-1": {m: contrast(a, b, m, keys=genuine) for m in ("solved", "rounds")}},
        "regressions": {"A1-1_minus_A1-0": regressions.summarize(per_episode, "A1-0", "A1-1"),
                        "A1-2_minus_A1-1": regressions.summarize(per_episode, "A1-1", "A1-2")},
        "robustness_gee_solved_A1-2_vs_A1-1": gee_solved(a, b),
        "not_done": ["mixed-effects logistic regression: replaced by the GEE above (no standard frequentist "
                     "mixed logistic model in statsmodels; declared substitution, DECISIONS 2026-12-03)"],
    }
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "results.json"), "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
