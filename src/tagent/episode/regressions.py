"""Regressions: rounds whose new program breaks a test the previous program passed.

Secondary, descriptive measure (DECISIONS 2026-12-01, "Regression measure"),
following Andrew's finding that students often replace a nearly correct program
with a worse one.

The verifier runs the tests in a fixed order and stops at the first failure,
so ``tests_passed`` is the number of tests passed before the first failure. A
round **regresses** when its program fails at an earlier test than the program
it replaced: it then certainly fails a test the previous program passed. A
breakage after the previous program's first failure cannot be seen, so the
counts are a lower bound. Round 1 is compared with the starter's own result.
"""

from __future__ import annotations

from typing import Any, Iterable

from tagent.stats import paired_bootstrap


def _passed(result: dict[str, Any] | None) -> int | None:
    if not result or result.get("tests_passed") is None:
        return None
    return int(result["tests_passed"])


def episode_regressions(trace_records: Iterable[dict[str, Any]], starter_passed: dict[tuple[str, str], int],
                        conditions: Iterable[str]) -> dict[str, dict[str, Any]]:
    """Per finished episode: rounds compared, rounds regressed, rounds improved.

    ``starter_passed`` maps (problem_id, starter_id) to the starter's tests passed.
    A round without a comparable result on either side is not counted.
    """
    wanted = set(conditions)
    rounds: dict[str, dict[int, dict[str, Any]]] = {}
    episodes: dict[str, dict[str, Any]] = {}
    for record in trace_records:
        if record.get("condition") not in wanted:
            continue
        if record["type"] == "episode":
            episodes[record["episode_id"]] = record
        elif record["type"] == "round":
            rounds.setdefault(record["episode_id"], {})[int(record["round"])] = record
    out = {}
    for episode_id, episode in episodes.items():
        mine = rounds.get(episode_id, {})
        before = starter_passed.get((episode["problem_id"], str(episode["starter_id"])))
        compared = regressed = improved = 0
        for k in sorted(mine):
            after = _passed(mine[k].get("verifier_result"))
            if before is not None and after is not None:
                compared += 1
                regressed += after < before
                improved += after > before
            before = after if after is not None else before
        out[episode_id] = {"condition": episode["condition"], "problem_id": episode["problem_id"],
                           "starter_id": str(episode["starter_id"]), "compared": compared,
                           "regressed": regressed, "improved": improved}
    return out


def summarize(per_episode: dict[str, dict[str, Any]], left: str, right: str, seed: int = 20261201) -> dict[str, Any]:
    """Per condition: share of rounds and of episodes that regress; paired episode difference right - left."""
    result = {}
    for condition in (left, right):
        eps = [e for e in per_episode.values() if e["condition"] == condition]
        rounds = sum(e["compared"] for e in eps)
        result[condition] = {
            "episodes": len(eps), "rounds_compared": rounds,
            "round_regression_rate": sum(e["regressed"] for e in eps) / rounds if rounds else None,
            "round_improvement_rate": sum(e["improved"] for e in eps) / rounds if rounds else None,
            "episode_regression_rate": sum(e["regressed"] > 0 for e in eps) / len(eps) if eps else None,
        }

    def by_starter(condition):
        return {(e["problem_id"], e["starter_id"]): e for e in per_episode.values() if e["condition"] == condition}

    l, r = by_starter(left), by_starter(right)
    pairs = [(pid, float(l[(pid, sid)]["regressed"] > 0), float(r[(pid, sid)]["regressed"] > 0))
             for (pid, sid) in sorted(set(l) & set(r))]
    return {"conditions": result,
            "episode_regression_difference": {"contrast": f"{right} - {left}", **paired_bootstrap(pairs, seed=seed)},
            "note": "Lower bound: the verifier stops at the first failing test. Secondary and descriptive."}
