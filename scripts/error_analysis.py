"""Error analysis for the final report (DECISIONS 2026-12-04, error-analysis entry).

Descriptive and exploratory, decided after the Test results were known. Reads
the existing Test traces only; no model calls. Four parts:

1. Failure profile of unsolved (and, for comparison, solved) episodes in
   B (A1-1) and C (A1-2, pool a), from trace fields (TEST_PLAN section 13).
2. Solved within 5 for A, B, C by problem rating band and by the starter's
   failure kind, with C - B by problem-clustered bootstrap (2,000 resamples).
3. Retrieval relevance in C: tag overlap, rating gap and failure-kind match
   between each Test round and its retrieved Train records; lesson specificity;
   compared between starters solved only by C, only by B, and by both.
4. Two starters for qualitative reading (one solved only by C, one only by
   B), drawn with seed 20261204. Only ids are written; no restricted text.

    uv run --no-sync python scripts/error_analysis.py
"""

from __future__ import annotations

import json
import os
import random
import sys
from collections import Counter, defaultdict

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.data.clean_codeforces import load_problem  # noqa: E402
from tagent.episode.outcomes import contrast, outcomes  # noqa: E402

TRACE = "outputs/runs/test_tier1/trace.jsonl"
STARTERS = "data/splits/codeforces/starters_test.jsonl"
RECORDS = "data/memory/v1/records.jsonl"
OUT = "outputs/analysis/error_v1"
SEED = 20261204
CONDS = {"A": "A1-0", "B": "A1-1", "C": "A1-2"}
BANDS = [("<= 1000", 0, 1000), ("1100-1400", 1100, 1400), (">= 1500", 1500, 10**6)]


def read_jsonl(path):
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)


def band(rating):
    for name, low, high in BANDS:
        if rating is not None and low <= rating <= high:
            return name
    return "unrated"


def load_rounds():
    """{(condition, problem, starter): [slim round, ...]} sorted by round; episode records."""
    rounds, episodes = defaultdict(list), []
    for r in read_jsonl(TRACE):
        if r.get("type") == "episode":
            episodes.append(r)
        elif r.get("type") == "round" and r["condition"] in ("A1-1", "A1-2"):
            v = r["verifier_result"] or {}
            attempts = r.get("teacher_attempts") or []
            rejects = sum(1 for a in attempts if (a.get("gatekeeper") or {}).get("decision") == "reject")
            mem = r.get("memory") or {}
            rounds[(r["condition"], r["problem_id"], str(r["starter_id"]))].append({
                "round": r["round"], "passed": bool(v.get("passed")),
                "tests_passed": v.get("tests_passed"), "tests_total": v.get("tests_total"),
                "kind": (v.get("failure") or {}).get("kind"),
                "unchanged": r.get("program_after") == r.get("program_before"),
                "fallback": bool(r.get("fallback")), "attempts": len(attempts), "rejects": rejects,
                "records": mem.get("records") or [], "lessons": mem.get("lessons") or []})
    for v in rounds.values():
        v.sort(key=lambda x: x["round"])
    return rounds, episodes


def profile(eps, rounds, starters, cond):
    """Share of episodes with each failure feature (TEST_PLAN section 13)."""
    n = len(eps)
    if n == 0:
        return {"episodes": 0}
    c = Counter()
    final_kind = Counter()
    for key in eps:
        rs = rounds[(cond, *key)]
        start = starters[key]["tests_passed"]
        passed = [x["tests_passed"] for x in rs if x["tests_passed"] is not None]
        c["no_progress"] += bool(passed) and max(passed) <= start
        c["regression"] += any(b < a for a, b in zip([start] + passed, passed))
        c["student_unchanged_any_round"] += any(x["unchanged"] for x in rs)
        c["gatekeeper_reject_any_round"] += any(x["rejects"] for x in rs)
        c["fallback_any_round"] += any(x["fallback"] for x in rs)
        c["same_failure_kind_every_round"] += len({x["kind"] for x in rs}) == 1 and rs[0]["kind"] is not None
        if not rs[-1]["passed"]:
            final_kind[rs[-1]["kind"] or "unknown"] += 1
    return {"episodes": n, **{k: round(v / n, 3) for k, v in sorted(c.items())},
            "final_failure_kind": dict(final_kind.most_common())}


def jaccard(a, b):
    a, b = set(a), set(b)
    return len(a & b) / len(a | b) if a | b else None


def mean(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 3) if xs else None


def main():
    rounds, episode_records = load_rounds()
    out = outcomes(episode_records)
    eps = {letter: out[cond] for letter, cond in CONDS.items()}
    starters = {}
    for s in read_jsonl(STARTERS):
        r1 = s.get("round1_result") or {}
        starters[(s["problem_id"], str(s["submission_id"]))] = {
            "tests_passed": r1.get("tests_passed") or 0, "kind": (r1.get("failure") or {}).get("kind") or s.get("failure_kind")}
    problems = {pid: load_problem(pid) for pid in {k[0] for k in eps["B"]}}
    keys = sorted(set(eps["A"]) & set(eps["B"]) & set(eps["C"]))
    missing = [k for k in keys if k not in starters]
    if missing:
        raise SystemExit(f"{len(missing)} starters missing from {STARTERS}")
    result = {"note": "descriptive, exploratory; DECISIONS 2026-12-04 error-analysis entry", "starters": len(keys)}

    # 1. Failure profile.
    part1 = {}
    for letter in ("B", "C"):
        cond = CONDS[letter]
        unsolved = {k: v for k, v in eps[letter].items() if not v["solved"]}
        solved = {k: v for k, v in eps[letter].items() if v["solved"]}
        part1[letter] = {"unsolved": profile(unsolved, rounds, starters, cond),
                         "solved": profile(solved, rounds, starters, cond)}
    both = [k for k in keys if not eps["B"][k]["solved"] and not eps["C"][k]["solved"]]
    part1["unsolved_in_both_B_and_C"] = {"starters": len(both), "problems": len({k[0] for k in both}),
                                         "of_which_unsolved_in_A": sum(not eps["A"][k]["solved"] for k in both)}
    result["failure_profile"] = part1

    # 2. By difficulty band and starter failure kind.
    def by_group(group_of):
        groups = defaultdict(set)
        for k in keys:
            groups[group_of(k)].add(k)
        table = {}
        for g, ks in sorted(groups.items()):
            row = {"starters": len(ks), "problems": len({k[0] for k in ks})}
            for letter in ("A", "B", "C"):
                row[f"solved_{letter}"] = round(sum(eps[letter][k]["solved"] for k in ks) / len(ks), 3)
            c = contrast(eps["B"], eps["C"], "solved", keys=ks)
            row["C_minus_B"] = {x: c[x] for x in ("difference", "low", "high", "p", "discordant") if x in c}
            table[g] = row
        return table

    result["by_rating_band"] = by_group(lambda k: band(problems[k[0]].get("rating")))
    result["by_starter_failure_kind"] = by_group(lambda k: starters[k]["kind"] or "unknown")

    # 3. Retrieval relevance in C.
    recs = {r["record_id"]: r for r in read_jsonl(RECORDS)}
    groups = {"only_C_solved": [k for k in keys if eps["C"][k]["solved"] and not eps["B"][k]["solved"]],
              "only_B_solved": [k for k in keys if eps["B"][k]["solved"] and not eps["C"][k]["solved"]],
              "both_solved": [k for k in keys if eps["B"][k]["solved"] and eps["C"][k]["solved"]],
              "neither_solved": both}
    part3 = {}
    for name, ks in groups.items():
        tag_j, gap, kind_match, same_tag_record, lesson_specific, n_rounds, unknown = [], [], [], [], [], 0, 0
        for k in ks:
            p = problems[k[0]]
            before = starters[k]["kind"]
            for x in rounds[("A1-2", *k)]:
                n_rounds += 1
                for rid in x["records"]:
                    rec = recs.get(rid)
                    if rec is None:
                        unknown += 1
                        continue
                    tag_j.append(jaccard(p.get("tags") or [], rec.get("tags") or []))
                    same_tag_record.append(bool(set(p.get("tags") or []) & set(rec.get("tags") or [])))
                    if p.get("rating") and rec.get("rating"):
                        gap.append(abs(p["rating"] - rec["rating"]))
                    kind_match.append(rec.get("failure_kind") == before)
                for lid in x["lessons"]:
                    lesson_specific.append(not lid.startswith("*|"))
                before = x["kind"] or before
        part3[name] = {"starters": len(ks), "rounds": n_rounds,
                       "records_retrieved": len(tag_j), "records_not_found": unknown,
                       "mean_tag_jaccard": mean(tag_j), "share_records_sharing_a_tag": mean(same_tag_record),
                       "mean_rating_gap": mean(gap), "share_records_same_failure_kind": mean(kind_match),
                       "lessons_shown": len(lesson_specific), "share_lessons_tag_specific": mean(lesson_specific)}
    result["retrieval_relevance"] = part3

    # 4. Qualitative examples (ids only).
    rng = random.Random(SEED)
    result["qualitative_examples"] = {
        name: dict(zip(("problem_id", "starter_id"), rng.choice(sorted(groups[name]))))
        for name in ("only_C_solved", "only_B_solved")}

    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "results.json"), "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
