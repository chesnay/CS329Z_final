"""Blinded rating app and pair builder (RQ3).

    uv run pytest tests/test_rating.py -v
"""

import json
import threading
import urllib.parse
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

from tagent.rating.app import PAIRS_PER_PERSON, Study, item_page, make_handler
from tagent.rating.pairs import build_pairs

ANSWERS = {"preference": "A", "help_A": "4", "help_B": "2", "giveaway_A": "no", "giveaway_B": "yes"}


def pair(i, left="<b>memory</b> feedback", right="plain feedback"):
    return {"pair_id": f"p{i}", "problem_id": f"{i}/A", "starter_id": "s",
            "problem": {"title": "T<script>", "description": "d", "input_format": "i", "output_format": "o",
                        "examples": [{"input": "1", "output": "2"}]},
            "program": "print(1) # </pre><script>alert(1)</script>", "evidence": "wrong answer",
            "feedback": {"A1-2": left, "A1-1": right}}


def test_assignment_is_balanced_and_order_is_random(tmp_path):
    study = Study([pair(i) for i in range(12)], tmp_path, seed=1)
    first, second = study.start("beginner", None), study.start("advanced", None)
    ids = lambda code: {it["pair_id"] for it in study.sessions[code]["items"]}
    assert len(ids(first)) == PAIRS_PER_PERSON
    # the second participant gets the unrated pairs first
    assert len(ids(first) | ids(second)) == min(12, 2 * PAIRS_PER_PERSON)
    sides = [it["A"] for code in (first, second) for it in study.sessions[code]["items"]]
    assert set(sides) == {"A1-1", "A1-2"}


def test_page_is_blind_and_escaped(tmp_path):
    study = Study([pair(0)], tmp_path, seed=1)
    code = study.start("beginner", None)
    text = item_page(study, code, 0)[1]
    assert "A1-1" not in text and "A1-2" not in text and "memory" in text
    assert "<script>" not in text and "&lt;script&gt;" in text and "<b>memory" not in text


def test_answers_are_required_stored_once_and_emails_kept_apart(tmp_path):
    study = Study([pair(i) for i in range(3)], tmp_path, seed=1)
    code = study.start("intermediate", "someone@example.org")
    with pytest.raises(ValueError):
        study.record(code, 0, {**ANSWERS, "help_B": "9"})
    study.record(code, 0, ANSWERS)
    study.record(code, 0, {**ANSWERS, "preference": "B"})  # back button: ignored
    rows = study._read("ratings.jsonl")
    assert len(rows) == 1 and rows[0]["preference"] == "A" and {rows[0]["A"], rows[0]["B"]} == {"A1-1", "A1-2"}
    assert "email" not in json.dumps(rows) + json.dumps(study._read("participants.jsonl"))
    assert study._read("emails.jsonl")[0]["email"] == "someone@example.org"
    assert study.withdraw(code) == {"participants.jsonl": 1, "ratings.jsonl": 1, "emails.jsonl": 1}
    assert study._read("ratings.jsonl") == [] and study._read("emails.jsonl") == []


def test_study_needs_one_pair_of_conditions(tmp_path):
    bad = pair(1)
    bad["feedback"] = {"A1-0": "x", "A1-1": "y"}
    with pytest.raises(ValueError):
        Study([pair(0), bad], tmp_path)


def test_kiosk_flow_over_http(tmp_path):
    study = Study([pair(i) for i in range(PAIRS_PER_PERSON)], tmp_path, seed=2)
    server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(study))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"

    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *args, **kwargs):
            return None

    opener = urllib.request.build_opener(NoRedirect)

    def post(path, data):
        try:
            opener.open(base + path, urllib.parse.urlencode(data).encode())
        except urllib.error.HTTPError as response:
            return response.code, response.headers.get("Location")

    try:
        assert "agree to take part" in urllib.request.urlopen(base + "/").read().decode()
        assert post("/start", {"experience": "beginner"})[0] == 400  # no consent
        status, location = post("/start", {"experience": "beginner", "consent": "yes"})
        assert status == 303
        for _ in range(PAIRS_PER_PERSON):
            assert "Feedback A" in urllib.request.urlopen(base + location).read().decode()
            path = "/rate?" + urllib.parse.urlparse(location).query.replace("i=", "i=")
            status, location = post(path, ANSWERS)
        assert location.startswith("/done")
        assert len(study._read("ratings.jsonl")) == PAIRS_PER_PERSON
    finally:
        server.shutdown()


def round_rec(eid, cond, feedback, fallback=False, program="p", starter="s1"):
    return {"type": "round", "episode_id": eid, "condition": cond, "problem_id": "1/A", "starter_id": starter,
            "round": 1, "program_before": program, "evidence": "ev", "delivered_feedback": feedback, "fallback": fallback}


def write(path, records):
    path.write_text("".join(json.dumps(r) + "\n" for r in records))
    return path


def test_pairs_use_round_one_of_finished_episodes_only(tmp_path):
    problem = {"title": "T", "description": "d", "examples": [{"input": "1", "output": "1"}],
               "official_tests": [{"input": "SECRET", "output": "HIDDEN"}]}
    left = write(tmp_path / "l.jsonl", [round_rec("e1", "A1-1", "plain"), {"type": "episode", "episode_id": "e1", "condition": "A1-1"},
                                        round_rec("e2", "A1-1", "unfinished", starter="s2")])
    right = write(tmp_path / "r.jsonl", [round_rec("f1", "A1-2", "with memory"), {"type": "episode", "episode_id": "f1", "condition": "A1-2"},
                                         round_rec("f2", "A1-2", "x", starter="s2"), {"type": "episode", "episode_id": "f2", "condition": "A1-2"}])
    pairs, skipped = build_pairs((left, "A1-1"), (right, "A1-2"), lambda pid: problem)
    assert len(pairs) == 1 and pairs[0]["feedback"] == {"A1-1": "plain", "A1-2": "with memory"}
    assert "SECRET" not in json.dumps(pairs) and skipped["only_one_side"] == 1
    bad = write(tmp_path / "b.jsonl", [round_rec("g1", "A1-2", "y", program="other"), {"type": "episode", "episode_id": "g1", "condition": "A1-2"}])
    with pytest.raises(ValueError):
        build_pairs((left, "A1-1"), (bad, "A1-2"), lambda pid: problem)


def test_header_shows_course_and_optional_logo(tmp_path):
    from tagent.rating.app import consent_page, page

    text = page(*consent_page()).decode()
    assert "CS 329Z: Engineering AI Agents" in text and "Stanford / Fall 2026" in text and "/logo" not in text
    assert "<img src='/logo'" in page(*consent_page(), logo=True).decode()
    with pytest.raises(ValueError):
        make_handler(Study([pair(0)], tmp_path), tmp_path / "missing.png")


def test_consent_mentions_publication_and_irb_or_practice():
    from tagent.rating.app import consent_page

    practice = consent_page()[1]
    assert "may be included in a research publication" in practice and "Practice session" in practice
    assert "{irb}" not in practice
    assert "Stanford IRB: IRB-1." in consent_page("IRB-1")[1]


def test_no_python_experience_records_nothing(tmp_path):
    from tagent.rating.app import NotEligibleParticipant

    study = Study([pair(0)], tmp_path)
    with pytest.raises(NotEligibleParticipant):
        study.start("none", "someone@example.org")
    assert study._read("participants.jsonl") == [] and study._read("emails.jsonl") == []
