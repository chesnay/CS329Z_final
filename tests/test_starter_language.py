"""Source-language policy and the replacement merge (data quality; option A)."""

import importlib.util
import os

from tagent.data.language_policy import language_eligible, language_label
from tagent.data.starters import is_eligible

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("replace", os.path.join(ROOT, "scripts", "replace_ineligible_starters.py"))
replace = importlib.util.module_from_spec(spec)
spec.loader.exec_module(replace)

GOOD = "n = int(input())\nfor i in range(n):\n    print(i)\n"
PY2 = "n = int(raw_input())\nfor i in range(n):\n    print(i)\n"
CPP = "#include <iostream>\nusing namespace std;\nint main() {\n    int n; cin >> n;\n    cout << n;\n}\n"


def test_policy_keeps_python3_and_rejects_others():
    assert language_eligible(GOOD)
    assert language_label(PY2)["status"] == "review_required"
    assert language_label(CPP)["status"] == "excluded"
    assert is_eligible({"verdict": "WRONG_ANSWER", "source": GOOD, "submission_id": "1"})
    assert not is_eligible({"verdict": "WRONG_ANSWER", "source": PY2, "submission_id": "2"})


def row(pid, sid, rank, source=GOOD):
    return {"problem_id": pid, "submission_id": sid, "rank": rank, "source": source, "reverify": {"status": "agrees"}}


def test_merge_keeps_eligible_rows_and_fills_gaps_in_order():
    old = [row("1/A", "a", 1), row("1/A", "b", 2, PY2), row("1/A", "c", 3), row("2/A", "x", 1)]
    new = [{"problem_id": "1/A", "submission_id": s, "rank": i, "source": GOOD} for i, s in enumerate("acde", 1)]
    rows, replaced, added = replace.merge(old, new, quota=3)
    assert [(r["problem_id"], r["submission_id"], r["rank"]) for r in rows] == [
        ("1/A", "a", 1), ("1/A", "c", 2), ("1/A", "d", 3), ("2/A", "x", 1)]
    assert rows[0]["reverify"] == {"status": "agrees"} and "reverify" not in rows[2]
    assert [r["submission_id"] for r in replaced] == ["b"] and [a["submission_id"] for a in added] == ["d"]
    assert all(r["source_language"]["status"] == "eligible" for r in rows)
    assert replace.short_after(old, rows) == []
