"""Pairs of feedback messages for blinded human rating (RQ3; TEST_PLAN.md E11).

A pair holds the round-1 feedback of two conditions on the same starter. In
round 1 every condition's teacher sees the unchanged starter and its test
result, so the two messages differ only in the condition (for RQ3: memory).

A pair carries only what a rater may see: the problem statement, the public
examples, the starter program, the evidence shown to the student, and the two
messages. Hidden tests, diagnoses, Gatekeeper votes, and memory never enter it.
Pairs are skipped when either message is the "try again" fallback or both are
identical, since there would be nothing to compare.
"""

from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path
from typing import Any, Callable

from tagent.data.statement_math import restore_statement_math

SCHEMA = "tagent-rating-pair-v1"


def round_one_feedback(trace_path: str | Path, condition: str) -> dict[tuple[str, str], dict[str, Any]]:
    """Round-1 records of finished episodes, keyed by (problem, starter)."""
    finished, rounds = set(), {}
    with open(trace_path, encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            record = json.loads(line)
            if record.get("condition") != condition:
                continue
            if record["type"] == "episode":
                finished.add(record["episode_id"])
            elif record["type"] == "round" and record["round"] == 1:
                rounds[record["episode_id"]] = record
    return {(r["problem_id"], str(r["starter_id"])): r for eid, r in rounds.items() if eid in finished}


def public_problem(problem: dict[str, Any]) -> dict[str, Any]:
    """The statement as a student would read it; no hidden tests."""
    def text(key):
        return restore_statement_math(problem.get(key) or "")

    return {
        "title": problem.get("title") or "",
        "description": text("description"),
        "input_format": text("input_format"),
        "output_format": text("output_format"),
        "examples": [{"input": e.get("input", ""), "output": e.get("output", "")} for e in (problem.get("examples") or [])],
    }


def pair_id(left: str, right: str, problem_id: str, starter_id: str) -> str:
    return hashlib.sha256(f"{left}|{right}|{problem_id}|{starter_id}".encode()).hexdigest()[:12]


def build_pairs(
    left: tuple[str | Path, str] | tuple[str | Path, str, str],
    right: tuple[str | Path, str] | tuple[str | Path, str, str],
    load_problem: Callable[[str], dict[str, Any]],
    n: int | None = None,
    seed: int = 20261201,
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Pairs of round-1 feedback from two (trace path, condition[, label]) sources.

    The label names each side in the pair (default: the condition); it lets two
    runs of the same condition be compared, for example two teachers.

    Returns the pairs (a seeded random sample of at most ``n``, at most one per
    problem) and counts of what was skipped and why.
    """
    a, b = round_one_feedback(*left[:2]), round_one_feedback(*right[:2])
    left_label, right_label = (left[2] if len(left) > 2 else left[1]), (right[2] if len(right) > 2 else right[1])
    if left_label == right_label:
        raise ValueError("the two sides need different labels")
    skipped = {"only_one_side": len(set(a) ^ set(b)), "fallback": 0, "identical": 0, "same_problem": 0}
    candidates = []
    for key in sorted(set(a) & set(b)):
        ra, rb = a[key], b[key]
        if ra["program_before"] != rb["program_before"] or ra["evidence"] != rb["evidence"]:
            raise ValueError(f"round 1 of {key} saw different programs or evidence in the two conditions")
        if ra["fallback"] or rb["fallback"]:
            skipped["fallback"] += 1
            continue
        if ra["delivered_feedback"].strip() == rb["delivered_feedback"].strip():
            skipped["identical"] += 1
            continue
        candidates.append((key, ra, rb))
    rng = random.Random(seed)
    rng.shuffle(candidates)
    pairs, problems = [], set()
    for (problem_id, starter_id), ra, rb in candidates:
        if problem_id in problems:
            skipped["same_problem"] += 1
            continue
        problems.add(problem_id)
        pairs.append({
            "schema": SCHEMA,
            "pair_id": pair_id(left_label, right_label, problem_id, starter_id),
            "problem_id": problem_id,
            "starter_id": starter_id,
            "problem": public_problem(load_problem(problem_id)),
            "program": ra["program_before"],
            "evidence": ra["evidence"],
            "feedback": {left_label: ra["delivered_feedback"], right_label: rb["delivered_feedback"]},
            "sources": {left_label: ra["episode_id"], right_label: rb["episode_id"]},
        })
        if n is not None and len(pairs) == n:
            break
    return pairs, skipped
