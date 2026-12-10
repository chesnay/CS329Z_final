"""Paired t-tests on the Test runs, requested by François on 2026-12-04 after the results were known.

Supplementary to the declared D10 analysis (problem-clustered bootstrap,
scripts/analyze_test.py), not a replacement. Two-sided. For each comparison
and each co-primary measure (solved within 5; mean rounds, unsolved = 6):

- starter-level paired t-test (509 pairs; ignores that starters of one
  problem are correlated, so its p-values are too small);
- problem-level paired t-test (mean difference per problem, 104 problems;
  respects the clustering, the one to quote).

    uv run --no-sync python scripts/ttests_test.py
"""

import json
import os
import sys

from scipy import stats

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.episode.outcomes import outcomes  # noqa: E402

# (label, minuend, subtrahend): difference = minuend - subtrahend
COMPARISONS = [
    ("A vs B: feedback effect", "A1-1", "A1-0"),
    ("B vs C: RQ1", "A1-2", "A1-1"),
    ("C vs D: RQ2, adding lessons to records", "A1-2", "A1-R"),
    ("C vs E: RQ2, adding records to lessons", "A1-2", "A1-L"),
]


def read(path):
    with open(path, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def ttest(diffs):
    t = stats.ttest_1samp(diffs, 0.0)
    ci = t.confidence_interval(0.95)
    return {"n": len(diffs), "mean": float(sum(diffs) / len(diffs)), "low": float(ci.low), "high": float(ci.high),
            "t": float(t.statistic), "df": int(t.df), "p_two_sided": float(t.pvalue)}


def main():
    runs = ["outputs/runs/test_tier1", "outputs/runs/test_tier2"]
    out = outcomes([r for run in runs for r in read(os.path.join(run, "trace.jsonl"))])
    result = {"note": __doc__.split("\n\n")[1].replace("\n", " "), "runs": runs, "comparisons": []}
    for label, plus, minus in COMPARISONS:
        keys = sorted(set(out[plus]) & set(out[minus]))
        row = {"comparison": label, "difference": f"{plus} - {minus}"}
        for measure in ("solved", "rounds"):
            diffs = [float(out[plus][k][measure]) - float(out[minus][k][measure]) for k in keys]
            by_problem = {}
            for k, d in zip(keys, diffs):
                by_problem.setdefault(out[plus][k]["problem_id"], []).append(d)
            row[measure] = {"starter_level": ttest(diffs),
                            "problem_level": ttest([sum(v) / len(v) for v in by_problem.values()])}
        result["comparisons"].append(row)
    os.makedirs("outputs/analysis/test_v1", exist_ok=True)
    with open("outputs/analysis/test_v1/ttests.json", "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
    for row in result["comparisons"]:
        for measure in ("solved", "rounds"):
            for level in ("starter_level", "problem_level"):
                r = row[measure][level]
                print(f"{row['comparison']:42} {measure:7} {level:14} n={r['n']:3} mean={r['mean']:+.4f} "
                      f"CI=({r['low']:+.4f},{r['high']:+.4f}) t={r['t']:+.2f} df={r['df']} p={r['p_two_sided']:.4g}")


if __name__ == "__main__":
    main()
