"""Outcomes and paired t-tests across Train, Dev and Test, one line per split and student.

Requested by François on 2026-12-04, after the Test results were known;
descriptive and supplementary to the declared analyses (D10 and the pilot
entries in DECISIONS.md). Letters as in the reports: A = A1-0 retry only,
B = A1-1 no memory, C = A1-2 full PTEM (pool a), D = A1-R records only,
E = A1-L lessons only; P = A1-P placebo; C(b) = A1-2 with memory pool (b).

Paired t-tests are two-sided, on the per-problem mean of the paired
differences (starters of one problem are correlated), for A vs B, B vs C,
C vs D and C vs E wherever both conditions were run on the same starters.
A run without summary.json is still in progress and is reported as such.

    uv run --no-sync python scripts/results_by_split.py
"""

import json
import os
import sys

from scipy import stats

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.episode.outcomes import describe, outcomes  # noqa: E402

RUNS = "outputs/runs"
# (split, student, teacher, {letter: (run, condition)})
COHORTS = [
    ("Train", "Ministral 3B", "Flash", {"B": ("train_build_a1_1", "A1-1")}),
    ("Dev", "Ministral 3B", "Flash", {"A": ("dev_student_pilot_ministral", "A1-0"),
                                      "B": ("dev_student_pilot_ministral", "A1-1"),
                                      "C": ("dev_memory_check_a1_2a", "A1-2")}),
    ("Dev", "Llama 3.2 3B", "Flash", {"A": ("dev_student_pilot_llama_3b", "A1-0"),
                                      "B": ("dev_student_pilot_llama_3b", "A1-1")}),
    ("Dev", "Llama 3.2 1B", "Flash", {"A": ("dev_student_pilot_llama_1b", "A1-0"),
                                      "B": ("dev_student_pilot_llama_1b", "A1-1")}),
    ("Dev (teacher pilot)", "Ministral 3B", "Flash", {"B": ("dev_teacher_pilot_flash", "A1-1")}),
    ("Dev (teacher pilot)", "Ministral 3B", "Pro", {"B": ("dev_teacher_pilot_pro", "A1-1")}),
    ("Test", "Ministral 3B", "Flash", {"A": ("test_tier1", "A1-0"), "B": ("test_tier1", "A1-1"),
                                       "C": ("test_tier1", "A1-2"), "D": ("test_tier2", "A1-R"),
                                       "E": ("test_tier2", "A1-L"), "P": ("test_tier2", "A1-P"),
                                       "C(b)": ("test_tier3_pool_b", "A1-2")}),
    ("Test", "Llama 3.2 3B", "Flash", {"A": ("test_llama_3b", "A1-0"), "B": ("test_llama_3b", "A1-1"),
                                       "C": ("test_llama_3b", "A1-2"), "D": ("test_llama_3b_rq2", "A1-R"),
                                       "E": ("test_llama_3b_rq2", "A1-L")}),
    ("Test (replication)", "Llama 3.2 3B", "Flash", {"B": ("test_llama_3b_rep2", "A1-1"),
                                                     "C": ("test_llama_3b_rep2", "A1-2")}),
    ("Test", "Llama 3.2 1B", "Flash", {"A": ("test_llama_1b", "A1-0"), "B": ("test_llama_1b", "A1-1"),
                                       "C": ("test_llama_1b", "A1-2")}),
]
COMPARISONS = [("A vs B", "B", "A"), ("B vs C", "C", "B"), ("C vs D", "C", "D"), ("C vs E", "C", "E")]


def read(path):
    with open(path, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


_cache = {}


def run_outcomes(run):
    if run not in _cache:
        trace = os.path.join(RUNS, run, "trace.jsonl")
        done = os.path.exists(os.path.join(RUNS, run, "summary.json"))
        _cache[run] = (outcomes(read(trace)) if os.path.exists(trace) else {}, done)
    return _cache[run]


def cost(run, condition):
    path = os.path.join(RUNS, run, "summary.json")
    return json.load(open(path, encoding="utf-8"))["by_condition"].get(condition, {}).get("cost_usd") if os.path.exists(path) else None


def ttest(diffs):
    t = stats.ttest_1samp(diffs, 0.0)
    ci = t.confidence_interval(0.95)
    return {"mean": float(sum(diffs) / len(diffs)), "low": float(ci.low), "high": float(ci.high),
            "t": float(t.statistic), "df": int(t.df), "p_two_sided": float(t.pvalue)}


def main():
    result = {"note": "descriptive and supplementary; see module docstring", "cohorts": []}
    for split, student, teacher, letters in COHORTS:
        cohort = {"split": split, "student": student, "teacher": teacher, "conditions": {}, "comparisons": []}
        episodes = {}
        for letter, (run, condition) in letters.items():
            out, done = run_outcomes(run)
            eps = out.get(condition, {})
            episodes[letter] = eps
            cohort["conditions"][letter] = {
                "run": run, "condition": condition, "complete": done, "episodes": len(eps),
                "problems": len({e["problem_id"] for e in eps.values()}), "cost_usd": cost(run, condition),
                **({k: v for k, v in describe(eps).items() if k in ("solved_within_r", "mean_rounds")} if eps else {})}
        for label, plus, minus in COMPARISONS:
            if plus not in letters or minus not in letters:
                continue
            if not (cohort["conditions"][plus]["complete"] and cohort["conditions"][minus]["complete"]):
                cohort["comparisons"].append({"comparison": label, "status": "run in progress"})
                continue
            keys = sorted(set(episodes[plus]) & set(episodes[minus]))
            row = {"comparison": label, "difference": f"{plus} - {minus}", "pairs": len(keys)}
            for measure in ("solved", "rounds"):
                by_problem = {}
                for k in keys:
                    d = float(episodes[plus][k][measure]) - float(episodes[minus][k][measure])
                    by_problem.setdefault(episodes[plus][k]["problem_id"], []).append(d)
                row["problems"] = len(by_problem)
                row[measure] = ttest([sum(v) / len(v) for v in by_problem.values()])
            cohort["comparisons"].append(row)
        result["cohorts"].append(cohort)
    os.makedirs("outputs/analysis/by_split", exist_ok=True)
    with open("outputs/analysis/by_split/results.json", "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)

    for c in result["cohorts"]:
        print(f"\n== {c['split']} | {c['student']} | teacher {c['teacher']}")
        for letter, v in c["conditions"].items():
            print(f"  {letter:5} {v['condition']:5} {v['run']:32} n={v['episodes']:4} problems={v['problems']:3} "
                  f"solved={v.get('solved_within_r', float('nan')):.3f} rounds={v.get('mean_rounds', float('nan')):.2f} "
                  f"cost={v['cost_usd']} {'' if v['complete'] else 'IN PROGRESS'}")
        for r in c["comparisons"]:
            if "status" in r:
                print(f"  {r['comparison']}: {r['status']}")
                continue
            for m in ("solved", "rounds"):
                x = r[m]
                print(f"  {r['comparison']} {m:6} {r['difference']} pairs={r['pairs']} problems={r['problems']} "
                      f"mean={x['mean']:+.4f} CI=({x['low']:+.4f},{x['high']:+.4f}) t={x['t']:+.2f} df={x['df']} p={x['p_two_sided']:.3g}")


if __name__ == "__main__":
    main()
