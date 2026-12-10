"""Declared analyses of the two Llama 3.2 3B follow-up runs on Test (exploratory).

Analyses as fixed in DECISIONS.md (2026-12-07, "Two Llama 3.2 3B follow-up
runs on Test, declared before they start"); measures as D10: solved within
R = 5 and mean rounds (unsolved = 6), paired by starter, 95% intervals from
the problem-clustered bootstrap with 2,000 resamples
(tagent.episode.outcomes.contrast), plus problem-level two-sided paired
t-tests (mean difference per problem). No correction for multiplicity.

(i) Replication of B vs C (run test_llama_3b_rep2, seed 20261207):
    C - B on the new run, with the reading rule fixed in advance:
    "replicated" if the solved C - B is positive and its interval excludes
    zero; "consistent" if positive with an interval including zero;
    "not replicated" if zero or negative. Also the pooled estimate over both
    runs: per starter, the mean of its two episodes per condition.
(ii) RQ2 components (run test_llama_3b_rq2: D = A1-R, E = A1-L), with B and C
    from test_llama_3b: C - D, C - E, D - B and E - B.

    uv run --no-sync python scripts/analyze_llama_followup.py
"""

import json
import os
import sys

from scipy import stats

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.episode.outcomes import contrast, describe, outcomes  # noqa: E402

RUNS = "outputs/runs"
FIRST, REP, RQ2 = "test_llama_3b", "test_llama_3b_rep2", "test_llama_3b_rq2"
OUT = "outputs/analysis/llama_followup/results.json"
MEASURES = ("solved", "rounds")


def run_outcomes(run):
    with open(os.path.join(RUNS, run, "trace.jsonl"), encoding="utf-8") as handle:
        return outcomes(json.loads(line) for line in handle if line.strip())


def problem_ttest(left, right, measure):
    """Problem-level paired t-test of right - left (mean difference per problem)."""
    by_problem = {}
    for key in sorted(set(left) & set(right)):
        diff = float(right[key][measure]) - float(left[key][measure])
        by_problem.setdefault(left[key]["problem_id"], []).append(diff)
    means = [sum(v) / len(v) for v in by_problem.values()]
    t = stats.ttest_1samp(means, 0.0)
    ci = t.confidence_interval(0.95)
    return {"problems": len(means), "mean": sum(means) / len(means), "low": float(ci.low), "high": float(ci.high),
            "t": float(t.statistic), "df": int(t.df), "p_two_sided": float(t.pvalue)}


def compare(left, right):
    """Bootstrap contrast and problem-level t-test of right - left, for both measures."""
    return {m: {"bootstrap": contrast(left, right, m), "problem_ttest": problem_ttest(left, right, m)} for m in MEASURES}


def pooled(first, second):
    """Per starter, the mean of its two episodes (one per run) for each measure."""
    return {k: {"problem_id": first[k]["problem_id"],
                "solved": (float(first[k]["solved"]) + float(second[k]["solved"])) / 2,
                "rounds": (first[k]["rounds"] + second[k]["rounds"]) / 2}
            for k in sorted(set(first) & set(second))}


def reading(solved):
    b = solved["bootstrap"]
    if b["difference"] <= 0:
        return "not replicated"
    return "replicated" if b["low"] > 0 else "consistent"


def main():
    first, rep, rq2 = run_outcomes(FIRST), run_outcomes(REP), run_outcomes(RQ2)
    B1, C1, B2, C2, D, E = first["A1-1"], first["A1-2"], rep["A1-1"], rep["A1-2"], rq2["A1-R"], rq2["A1-L"]
    for name, eps in [("B rep2", B2), ("C rep2", C2), ("D", D), ("E", E)]:
        if len(eps) != 509:
            raise SystemExit(f"{name}: {len(eps)} episodes, expected 509; run not complete")
    rep_c_b = compare(B2, C2)
    result = {
        "note": "Llama 3.2 3B follow-up runs on Test, declared analyses (DECISIONS 2026-12-07); exploratory",
        "runs": {"first": FIRST, "replication": REP, "rq2": RQ2},
        "describe": {"B first": describe(B1), "C first": describe(C1), "B rep2": describe(B2),
                     "C rep2": describe(C2), "D": describe(D), "E": describe(E)},
        "i_replication": {"C-B rep2": rep_c_b, "reading_rule": reading(rep_c_b["solved"]),
                          "C-B first (for reference)": compare(B1, C1),
                          "C-B pooled": compare(pooled(B1, B2), pooled(C1, C2))},
        "ii_rq2": {"C-D": compare(D, C1), "C-E": compare(E, C1), "D-B": compare(B1, D), "E-B": compare(B1, E)},
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
    for label, d in result["describe"].items():
        print(f"{label:8} n={d['episodes']} solved={d['solved_within_r']:.3f} rounds={d['mean_rounds']:.2f}")
    blocks = [("i", k, v) for k, v in result["i_replication"].items() if k != "reading_rule"]
    blocks += [("ii", k, v) for k, v in result["ii_rq2"].items()]
    for part, label, row in blocks:
        for m in MEASURES:
            b, t = row[m]["bootstrap"], row[m]["problem_ttest"]
            print(f"({part}) {label:26} {m:7} {b['difference']:+.3f} ({b['low']:+.3f} to {b['high']:+.3f}) "
                  f"boot p={b.get('p', float('nan')):.3f} | t-test p={t['p_two_sided']:.3f}")
    print("reading rule (i):", result["i_replication"]["reading_rule"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
