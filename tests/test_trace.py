"""Traces: JSON Lines record of truth and ATIF export (build plan W7; P7).

    uv run pytest tests/test_trace.py -v
"""

import json
import os

import pytest

from tagent.episode.trace import (
    EPISODE_FIELDS,
    ROUND_FIELDS,
    TraceWriter,
    code_fingerprint,
    code_version,
    episode_id,
    finished_episodes,
    read_trace,
    to_atif,
)

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def call(text, model="openrouter/google/gemini-3.8-flash"):
    return {
        "text": text, "reasoning": None, "settings": {"model_id": model, "reasoning_effort": "medium"},
        "provider_served": "Google", "response_id": "gen-1", "prompt_tokens": 100, "completion_tokens": 20,
        "reasoning_tokens": 5, "cost_usd": 0.001, "latency_sec": 1.2, "attempts": 1, "sent": {},
    }


def key(condition="A1-1"):
    eid = episode_id("run1", "672/A", "116584893", condition, 1)
    return {"run_id": "run1", "episode_id": eid, "problem_id": "672/A", "starter_id": "116584893",
            "split": "train", "condition": condition, "repetition": 1}


def round_record(number, solved=False):
    vote = {"vote": 1, "prompt": "Judge this feedback.", "call": call('{"accept": true}', "openrouter/openai/gpt-oss-120b")}
    return {
        **key(), "round": number, "student_instruction": "Fix the program.", "program_before": "print(1)\n",
        "student_calls": [call("print(2)\n", "openrouter/mistralai/ministral-3b-2512")], "program_after": "print(2)\n",
        "verifier_result": {"passed": solved, "failure": None if solved else {"kind": "wrong_answer", "test": 3, "sample": None}},
        "evidence": "Your program passed all samples but failed hidden test 3: wrong answer.",
        "teacher_diagnosis": None if solved else {"diagnosis": "extra line", "tries": [{"prompt": "Diagnose.", "call": call('{"diagnosis": "extra line"}')}]},
        "teacher_attempts": [] if solved else [{"attempt": 1, "prompt": "Diagnose.", "call": call("Your loop stops early."),
                                                 "gatekeeper": {"votes": [vote], "decision": "accept"}}],
        "delivered_feedback": None if solved else "Your loop stops early.", "fallback": False,
        "memory": None, "seconds": 3.1,
    }


def episode_record():
    totals = {"student": {"calls": 2, "prompt_tokens": 200, "completion_tokens": 40, "cost_usd": 0.002}}
    return {**key(), "rounds_run": 2, "solved": True, "solved_round": 2, "round_limit": 5, "totals": totals,
            "memory_snapshot_hash": None, "code_version": "abc"}


def test_records_round_trip_and_resume_set(tmp_path):
    writer = TraceWriter(tmp_path)
    writer.write_manifest({"run_id": "run1", "conditions": ["A1-1"]})
    writer.write_round(round_record(1))
    writer.write_round(round_record(2, solved=True))
    writer.write_episode(episode_record())
    records = read_trace(tmp_path / "trace.jsonl")
    assert [r["type"] for r in records] == ["round", "round", "episode"]
    assert records[0]["schema"] == "tagent-trace-v1"
    assert finished_episodes(tmp_path / "trace.jsonl") == {key()["episode_id"]}
    with pytest.raises(FileExistsError):
        writer.write_manifest({"run_id": "run1"})


def test_missing_fields_are_refused(tmp_path):
    writer = TraceWriter(tmp_path)
    record = round_record(1)
    del record["evidence"]
    with pytest.raises(ValueError, match="evidence"):
        writer.write_round(record)
    assert set(EPISODE_FIELDS) <= set(episode_record())
    assert set(ROUND_FIELDS) <= set(round_record(1))


def test_episode_exports_to_valid_atif():
    trajectory = to_atif(episode_record(), [round_record(1), round_record(2, solved=True)])
    data = json.loads(trajectory.model_dump_json(exclude_none=True))
    assert data["schema_version"] == "ATIF-v1.7"
    assert [s["step_id"] for s in data["steps"]] == [1, 2]
    roles = {sub["agent"]["name"] for sub in data["subagent_trajectories"]}
    assert roles == {"tagent-student", "tagent-teacher", "tagent-gatekeeper"}
    assert data["extra"]["solved_round"] == 2
    assert data["final_metrics"]["total_cost_usd"] == pytest.approx(0.002)


def test_traces_hold_no_environment_secrets(tmp_path, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "FAKE_VALUE_FOR_TEST_ONLY_123")
    writer = TraceWriter(tmp_path)
    writer.write_round(round_record(1))
    assert "FAKE_VALUE_FOR_TEST_ONLY_123" not in (tmp_path / "trace.jsonl").read_text(encoding="utf-8")


def test_code_version_reads_the_checked_out_commit():
    version = code_version(PROJECT_ROOT)
    assert version is None or len(version) == 40


def test_code_fingerprint_changes_with_the_code(tmp_path):
    (tmp_path / "src" / "tagent").mkdir(parents=True)
    module = tmp_path / "src" / "tagent" / "a.py"
    module.write_text("x = 1\n")
    first = code_fingerprint(tmp_path)
    assert set(first) == {"commit", "code_sha256"} and first["commit"] is None
    module.write_text("x = 2\n")
    assert code_fingerprint(tmp_path)["code_sha256"] != first["code_sha256"]
    assert len(code_fingerprint(PROJECT_ROOT)["code_sha256"]) == 64
