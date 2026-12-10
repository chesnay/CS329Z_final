"""Judge-validation package: sampling, sheet validation, rater agreement. No model call.

    uv run pytest tests/test_judge_validation.py -v
"""

import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("jv", Path(__file__).parents[1] / "scripts" / "judge_validation.py")
jv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(jv)


def rounds(n_problems):
    return [{"episode_id": f"e{p}{c}{s}", "problem_id": f"{p}/A", "condition": c, "starter_id": s}
            for p in range(n_problems) for c in ("A1-1", "A1-2") for s in (1, 2)]


def test_draw_is_balanced_one_per_problem_and_seeded():
    rs = rounds(50)
    judged = {f"{r['episode_id']}|1" for r in rs}
    chosen = jv.draw(rs, judged)
    assert len(chosen) == 40 and len({r["problem_id"] for r in chosen}) == 40
    assert sum(r["condition"] == "A1-1" for r in chosen) == 20
    assert [r["episode_id"] for r in chosen] == [r["episode_id"] for r in jv.draw(rs, judged)]
    # unjudged messages are never drawn
    assert not jv.draw(rs, set())


def test_rating_sheet_is_validated(tmp_path):
    sheet = tmp_path / "r.csv"
    sheet.write_text("item,leakage_judgment,leakage_category,leakage_rationale,comment\n"
                     "JV-01,leakage,key_insight,gives the idea,\nJV-02,approve,,,\n")
    assert jv.read_ratings(sheet, {"JV-01", "JV-02"}) == {"JV-01": "leakage", "JV-02": "approve"}
    sheet.write_text("item,leakage_judgment,leakage_category,leakage_rationale,comment\nJV-01,approve,key_insight,,\n")
    with pytest.raises(SystemExit):
        jv.read_ratings(sheet, {"JV-01"})
    with pytest.raises(SystemExit):  # an item without a rating
        jv.read_ratings(sheet.with_name("r.csv"), {"JV-01", "JV-02"})


def test_rater_kappa_ignores_uncertain():
    a = {"1": "leakage", "2": "approve", "3": "uncertain", "4": "leakage"}
    b = {"1": "leakage", "2": "approve", "3": "leakage", "4": "approve"}
    result = jv.rater_kappa(a, b)
    assert result["compared"] == 3 and result["agreement"] == pytest.approx(2 / 3)
