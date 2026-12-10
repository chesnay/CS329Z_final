"""Small statistics shared by the analyses (D10: paired by starter, clustered by problem)."""

from __future__ import annotations

import random


def paired_bootstrap(pairs: list[tuple[str, float, float]], n: int = 2000, seed: int = 20261201) -> dict[str, float]:
    """Mean of (right - left) over pairs, with a 95% interval resampling problems (clusters).

    ``pairs`` are (problem_id, left_value, right_value), one per starter.
    """
    by_problem: dict[str, list[float]] = {}
    for problem_id, left, right in pairs:
        by_problem.setdefault(problem_id, []).append(right - left)
    clusters = list(by_problem.values())
    if not clusters:
        return {"difference": float("nan"), "low": float("nan"), "high": float("nan"), "pairs": 0, "problems": 0}
    point = sum(sum(c) for c in clusters) / sum(len(c) for c in clusters)
    rng = random.Random(seed)
    draws = []
    for _ in range(n):
        sample = [clusters[rng.randrange(len(clusters))] for _ in clusters]
        draws.append(sum(sum(c) for c in sample) / sum(len(c) for c in sample))
    draws.sort()
    # Two-sided percentile-bootstrap p-value for "no difference" (share of draws on the far side of 0).
    below = sum(d <= 0 for d in draws) / n
    above = sum(d >= 0 for d in draws) / n
    return {"difference": point, "low": draws[int(0.025 * n)], "high": draws[int(0.975 * n) - 1],
            "p": min(1.0, 2 * min(below, above)), "resamples": n,
            "pairs": sum(len(c) for c in clusters), "problems": len(clusters)}


def holm(p_values: dict[str, float]) -> dict[str, float]:
    """Holm-adjusted p-values (family-wise error; valid under any dependence)."""
    order = sorted(p_values, key=lambda k: p_values[k])
    adjusted, running = {}, 0.0
    for i, key in enumerate(order):
        running = max(running, min(1.0, (len(order) - i) * p_values[key]))
        adjusted[key] = running
    return adjusted
