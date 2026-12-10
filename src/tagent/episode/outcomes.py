"""Episode outcomes and the D10 measures (DECISIONS 2026-12-01 04:56, 09:05, 10:25).

Per finished episode: solved within R, and rounds to pass with an unsolved
episode counted as R + 1 (its mean over episodes is the restricted mean rounds
to pass, horizon R + 1). Conditions are paired by starter (problem, starter)
and intervals resample whole problems (``tagent.stats.paired_bootstrap``).
"""

from __future__ import annotations

from typing import Any, Iterable

import numpy as np

from tagent.stats import paired_bootstrap

Key = tuple[str, str]


def outcomes(trace_records: Iterable[dict[str, Any]], round_limit: int = 5) -> dict[str, dict[Key, dict[str, Any]]]:
    """{condition: {(problem_id, starter_id): {"solved", "rounds", "problem_id"}}} from finished episodes."""
    out: dict[str, dict[Key, dict[str, Any]]] = {}
    for record in trace_records:
        if record.get("type") != "episode":
            continue
        key = (record["problem_id"], str(record["starter_id"]))
        solved = bool(record["solved"])
        rounds = int(record["solved_round"]) if solved else round_limit + 1
        mine = out.setdefault(record["condition"], {})
        if key in mine:
            raise ValueError(f"two episodes of {record['condition']} for starter {key}")
        mine[key] = {"solved": solved, "rounds": rounds, "problem_id": record["problem_id"]}
    return out


def describe(episodes: dict[Key, dict[str, Any]], round_limit: int = 5) -> dict[str, Any]:
    """Solved within R, restricted mean rounds, solved-by-round curve and per-round success."""
    n = len(episodes)
    rounds = [e["rounds"] for e in episodes.values()]
    by_round, per_round = [], []
    for k in range(1, round_limit + 1):
        by_round.append(sum(r <= k for r in rounds) / n)
        at_risk = sum(r >= k for r in rounds)  # still unsolved when round k starts
        per_round.append({"round": k, "at_risk": at_risk,
                          "success": sum(r == k for r in rounds) / at_risk if at_risk else None})
    return {"episodes": n, "solved_within_r": sum(e["solved"] for e in episodes.values()) / n,
            "mean_rounds": sum(rounds) / n, "solved_by_round": by_round, "per_round_success": per_round}


def contrast(left: dict[Key, dict[str, Any]], right: dict[Key, dict[str, Any]], measure: str,
             keys: set[Key] | None = None, n: int = 2000) -> dict[str, Any]:
    """Paired right - left on starters present in both (optionally restricted to ``keys``)."""
    shared = sorted(set(left) & set(right) & (keys if keys is not None else set(left)))
    pairs = [(left[k]["problem_id"], float(left[k][measure]), float(right[k][measure])) for k in shared]
    result = paired_bootstrap(pairs, n=n)
    if len(pairs) > 1:
        a, b = np.array([p[1] for p in pairs]), np.array([p[2] for p in pairs])
        result["per_starter_correlation"] = (float(np.corrcoef(a, b)[0, 1])
                                             if a.std() > 0 and b.std() > 0 else None)
    if measure == "solved":
        result["discordant"] = {"left_only": sum(p[1] > p[2] for p in pairs),
                                "right_only": sum(p[2] > p[1] for p in pairs)}
    return result


def gee_solved(left: dict[Key, dict[str, Any]], right: dict[Key, dict[str, Any]]) -> dict[str, Any]:
    """Robustness check for "solved within R" (declared substitute for mixed-effects, DECISIONS 2026-12-03).

    Logistic GEE: solved ~ condition (0 = left, 1 = right), episodes clustered by
    problem with an exchangeable working correlation, robust (sandwich) standard
    errors. A population-averaged odds ratio, not a mixed-model (conditional) one.
    """
    import warnings

    import statsmodels.api as sm

    keys = sorted(set(left) & set(right))
    y = [float(side[k]["solved"]) for side in (left, right) for k in keys]
    x = [0.0] * len(keys) + [1.0] * len(keys)
    groups = [k[0] for k in keys] * 2
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        model = sm.GEE(np.array(y), sm.add_constant(np.array(x)), groups=groups,
                       family=sm.families.Binomial(), cov_struct=sm.cov_struct.Exchangeable())
        fit = model.fit()
    low, high = fit.conf_int()[1]
    return {"model": "GEE logistic, exchangeable, clustered by problem, robust SE",
            "episodes": len(y), "problems": len(set(groups)),
            "log_odds": float(fit.params[1]), "odds_ratio": float(np.exp(fit.params[1])),
            "ci95_odds_ratio": [float(np.exp(low)), float(np.exp(high))], "p": float(fit.pvalues[1]),
            "working_correlation": float(fit.cov_struct.dep_params),
            "warnings": sorted({str(w.message) for w in caught})}
