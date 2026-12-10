"""D10 measures and Holm correction. No model or sandbox call.

    uv run pytest tests/test_outcomes.py -v
"""

import pytest

from tagent.episode.outcomes import contrast, describe, outcomes
from tagent.stats import holm


def ep(cond, problem, starter, solved, solved_round=None):
    return {"type": "episode", "condition": cond, "problem_id": problem, "starter_id": starter,
            "solved": solved, "solved_round": solved_round}


TRACE = [ep("A1-1", "1/A", 1, True, 3), ep("A1-1", "1/A", 2, False), ep("A1-1", "2/B", 3, True, 1),
         ep("A1-2", "1/A", 1, True, 1), ep("A1-2", "1/A", 2, True, 5), ep("A1-2", "2/B", 3, True, 1),
         {"type": "round", "condition": "A1-1", "problem_id": "1/A", "starter_id": 1}]


def test_unsolved_counts_as_r_plus_one_and_curve_is_cumulative():
    out = outcomes(TRACE)
    assert out["A1-1"][("1/A", "2")]["rounds"] == 6
    d = describe(out["A1-1"])
    assert d["solved_within_r"] == pytest.approx(2 / 3) and d["mean_rounds"] == pytest.approx(10 / 3)
    assert d["solved_by_round"] == pytest.approx([1 / 3, 1 / 3, 2 / 3, 2 / 3, 2 / 3])
    # round 3: two episodes still unsolved at its start, one passes
    assert d["per_round_success"][2] == {"round": 3, "at_risk": 2, "success": 0.5}


def test_contrast_is_paired_right_minus_left():
    out = outcomes(TRACE)
    solved = contrast(out["A1-1"], out["A1-2"], "solved", n=200)
    assert solved["difference"] == pytest.approx(1 / 3) and solved["pairs"] == 3 and solved["problems"] == 2
    assert solved["discordant"] == {"left_only": 0, "right_only": 1}
    rounds = contrast(out["A1-1"], out["A1-2"], "rounds", keys={("1/A", "1")}, n=200)
    assert rounds["difference"] == -2 and rounds["pairs"] == 1


def test_duplicate_episode_is_an_error():
    with pytest.raises(ValueError):
        outcomes([ep("A1-1", "1/A", 1, True, 1), ep("A1-1", "1/A", 1, False)])


def test_holm():
    assert holm({"a": 0.01, "b": 0.04}) == {"a": 0.02, "b": 0.04}
    assert holm({"a": 0.03, "b": 0.02}) == {"b": 0.04, "a": 0.04}


def test_gee_solved_finds_a_clear_effect_and_no_effect():
    import numpy as np

    from tagent.episode.outcomes import gee_solved

    rng = np.random.default_rng(0)
    keys = [(f"{p}/A", str(s)) for p in range(40) for s in range(4)]
    left = {k: {"solved": rng.random() < 0.3, "rounds": 6, "problem_id": k[0]} for k in keys}
    better = {k: {"solved": rng.random() < 0.8, "rounds": 1, "problem_id": k[0]} for k in keys}
    result = gee_solved(left, better)
    assert result["episodes"] == 320 and result["problems"] == 40
    assert result["odds_ratio"] > 3 and result["p"] < 0.001
    assert result["ci95_odds_ratio"][0] < result["odds_ratio"] < result["ci95_odds_ratio"][1]
    alike = {k: {"solved": rng.random() < 0.3, "rounds": 6, "problem_id": k[0]} for k in keys}
    same = gee_solved(left, alike)  # same success rate: no effect detected
    assert same["p"] > 0.05 and same["ci95_odds_ratio"][0] < 1 < same["ci95_odds_ratio"][1]
