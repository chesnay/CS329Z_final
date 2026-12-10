"""The episode loop, evidence, and student instruction (build plan W1).

No Docker and no live model: a stand-in runner writes trial folders, and
stand-in teacher and Gatekeeper return fixed results. The exporter and the
problem data are real.

    uv run pytest tests/test_episode_loop.py -v
"""

import asyncio
import importlib.util
import json
import os
from pathlib import Path

import pytest

from tagent.agents.gatekeeper import Decision
from tagent.data.clean_codeforces import load_problem, problem_ids
from tagent.episode.evidence import MAX_CHARS, render_evidence, truncate
from tagent.episode.instruction import render_instruction, statement_part
from tagent.episode.loop import (
    EpisodeConfig,
    InfrastructureError,
    Starter,
    run_episode,
)
from tagent.episode.trace import TraceWriter, read_trace

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPORTER_PATH = os.path.join(PROJECT_ROOT, "data", "example_code", "export_harbor_task.py")
PROGRAM = 'n=int(input())\nk=""\ni=1\nwhile i<n+1:\n     k+=str(i)\n     i+=1\nprint(k)\nprint(k[n-1])\n'
FIXED = "n=int(input())\nprint(''.join(map(str, range(1, 1001)))[n-1])\n"


def load_exporter():
    spec = importlib.util.spec_from_file_location("export_harbor_task", EXPORTER_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def exporter():
    return load_exporter()


def sample_failure(stdout="123\n3\n"):
    return {"passed": False, "failure": {"test": 1, "sample": 1, "kind": "wrong_answer", "stdout": stdout,
                                         "stderr": "", "exception_type": None, "line": None}}


def hidden_failure(test=8, kind="wrong_answer"):
    return {"passed": False, "failure": {"test": test, "sample": None, "kind": kind, "stdout": None,
                                         "stderr": None, "exception_type": "IndexError" if kind == "runtime_error" else None,
                                         "line": 6 if kind == "runtime_error" else None}}


PASSED = {"passed": True, "failure": None}
STARTER = Starter("672/A", "116584893", "train", PROGRAM, sample_failure())


class FakeRunner:
    """Each run writes a trial folder with the next scripted outcome."""

    def __init__(self, outcomes):
        self.outcomes, self.instructions = list(outcomes), []

    def run(self, task_dir, job_name):
        result, program, exception = self.outcomes.pop(0)
        self.instructions.append(Path(task_dir, "instruction.md").read_text(encoding="utf-8"))
        trial = Path(task_dir).parent.parent / "jobs" / job_name / "trial"
        (trial / "verifier").mkdir(parents=True)
        (trial / "agent").mkdir()
        (trial / "result.json").write_text(json.dumps({"exception_info": {"exception_type": exception} if exception else None}))
        (trial / "verifier" / "result.json").write_text(json.dumps(result))
        if program is not None:
            (trial / "agent" / "rewritten_solution.py").write_text(program)
        call = {"text": program or "prose", "prompt_tokens": 50, "completion_tokens": 10, "cost_usd": 0.0001, "attempts": 1}
        (trial / "agent" / "rewrite.json").write_text(json.dumps([{"attempt": 1, "call": call}]))
        return trial


class FakeTeacher:
    def __init__(self, feedback="Your program prints two lines; only one is expected."):
        self.feedback, self.contexts, self.diagnoses = feedback, [], 0

    async def diagnose(self, context, *, call_name):
        self.diagnoses += 1
        call = {"text": "{}", "prompt_tokens": 300, "completion_tokens": 30, "cost_usd": 0.001, "attempts": 1}
        return {"prompt": "D", "prompt_version": "3", "call": call, "diagnosis": "prints an extra line", "malformed": False}

    async def attempt(self, context, *, call_name, diagnosis=None, rejected_draft=None, malformed=False):
        self.contexts.append((context, rejected_draft, diagnosis))
        call = {"text": "{}", "prompt_tokens": 400, "completion_tokens": 60, "cost_usd": 0.002, "attempts": 1}
        return {"prompt": "P", "prompt_version": "1", "call": call,
                "parsed": {"diagnosis": "extra print", "feedback": self.feedback}, "malformed": False}


class FakeGatekeeper:
    def __init__(self, accept=True):
        self.accept, self.calls = accept, 0

    async def screen(self, **kwargs):
        self.calls += 1
        vote = {"vote": 1, "prompt": "G", "call": {"text": "{}", "cost_usd": 0.0001}, "accept": self.accept}
        return Decision(self.accept, "model", None, "majority", [vote])


def run(tmp_path, exporter, condition, outcomes, round_limit=5, teacher=None, gatekeeper=None, memory_provider=None):
    config = EpisodeConfig(run_id="t", condition=condition, student_model="m", round_limit=round_limit)
    writer = TraceWriter(tmp_path / "run")
    runner = FakeRunner(outcomes)
    episode = asyncio.run(
        run_episode(config, load_problem("672/A"), STARTER, 1, writer=writer, runner=runner, exporter=exporter,
                    work_dir=tmp_path / "work", teacher=teacher, gatekeeper=gatekeeper,
                    memory_provider=memory_provider)
    )
    return episode, read_trace(tmp_path / "run" / "trace.jsonl"), runner


def test_a1_0_uses_try_again_and_stops_on_pass(tmp_path, exporter):
    episode, records, runner = run(tmp_path, exporter, "A1-0", [(hidden_failure(), PROGRAM, None), (PASSED, FIXED, None)])
    assert episode["solved"] and episode["solved_round"] == 2 and episode["rounds_run"] == 2
    assert [r["type"] for r in records] == ["round", "round", "episode"]
    assert all(r["teacher_attempts"] == [] for r in records if r["type"] == "round")
    first = runner.instructions[0]
    assert "## Result of the last run\n\nSample 1: wrong answer." in first
    assert first.rstrip().endswith("## Teacher feedback\n\ntry again")
    assert "Codeforces judged" not in first
    assert "failed hidden test 8: wrong answer." in runner.instructions[1]


def test_round_limit_is_respected(tmp_path, exporter):
    outcomes = [(hidden_failure(), PROGRAM, None)] * 3
    episode, records, _ = run(tmp_path, exporter, "A1-1", outcomes, round_limit=3,
                              teacher=FakeTeacher(), gatekeeper=FakeGatekeeper())
    assert not episode["solved"] and episode["rounds_run"] == 3
    # one diagnosis and one feedback call per round
    assert episode["totals"]["teacher"]["calls"] == 6 and episode["totals"]["student"]["calls"] == 3


def test_accepted_feedback_reaches_the_student(tmp_path, exporter):
    _, records, runner = run(tmp_path, exporter, "A1-1", [(PASSED, FIXED, None)],
                             teacher=FakeTeacher(), gatekeeper=FakeGatekeeper())
    assert "Your program prints two lines; only one is expected." in runner.instructions[0]
    assert records[0]["fallback"] is False and records[0]["teacher_attempts"][0]["gatekeeper"]["decision"] == "accept"


def test_exhaustion_falls_back_to_try_again(tmp_path, exporter):
    teacher, gatekeeper = FakeTeacher(), FakeGatekeeper(accept=False)
    _, records, runner = run(tmp_path, exporter, "A1-1", [(PASSED, FIXED, None)], teacher=teacher, gatekeeper=gatekeeper)
    assert records[0]["fallback"] is True and records[0]["delivered_feedback"] == "try again"
    assert len(records[0]["teacher_attempts"]) == 3 and gatekeeper.calls == 3
    assert teacher.contexts[1][1] == teacher.feedback  # the retry shows the rejected draft
    assert teacher.diagnoses == 1  # a retry repeats only the feedback step
    assert "Your program prints two lines" not in runner.instructions[0]


def test_a_missing_program_keeps_the_previous_one(tmp_path, exporter):
    _, records, _ = run(tmp_path, exporter, "A1-0", [(hidden_failure(), None, None), (PASSED, FIXED, None)])
    assert records[0]["program_after"] is None and records[1]["program_before"] == PROGRAM


def test_infrastructure_failures_leave_no_episode_record(tmp_path, exporter):
    with pytest.raises(InfrastructureError):
        run(tmp_path, exporter, "A1-0", [(hidden_failure(), PROGRAM, "RuntimeError")])
    assert not (tmp_path / "run" / "trace.jsonl").exists()


class FakeMemory:
    def __init__(self, condition="A1-2"):
        self.condition, self.calls = condition, []
        self.snapshot = type("S", (), {"content_sha256": "abc"})()

    def __call__(self, problem, case_id, failure_kind, program, query):
        self.calls.append((case_id, failure_kind, query))
        return {"snapshot_hash": "abc", "records": ["r1"], "lessons": [], "text": "Past cases: one"}


def test_memory_rules_by_condition(tmp_path, exporter):
    with pytest.raises(ValueError, match="memory provider"):
        run(tmp_path, exporter, "A1-2", [], teacher=FakeTeacher(), gatekeeper=FakeGatekeeper())
    with pytest.raises(ValueError, match="must not receive memory"):
        run(tmp_path, exporter, "A1-1", [], teacher=FakeTeacher(), gatekeeper=FakeGatekeeper(), memory_provider=FakeMemory())
    with pytest.raises(ValueError, match="different condition"):
        run(tmp_path, exporter, "A1-R", [], teacher=FakeTeacher(), gatekeeper=FakeGatekeeper(), memory_provider=FakeMemory())


def test_memory_is_retrieved_each_round_with_the_current_failure(tmp_path, exporter):
    memory, teacher = FakeMemory(), FakeTeacher()
    episode, records, _ = run(tmp_path, exporter, "A1-2", [(hidden_failure(kind="runtime_error"), PROGRAM, None), (PASSED, FIXED, None)],
                              teacher=teacher, gatekeeper=FakeGatekeeper(), memory_provider=memory)
    assert [kind for _, kind, _ in memory.calls] == ["wrong_answer", "runtime_error"]
    assert [query for _, _, query in memory.calls] == ["prints an extra line"] * 2  # keyed on the diagnosis
    assert teacher.contexts[0][0].memory == "Past cases: one" and teacher.contexts[0][2] == "prints an extra line"
    assert records[0]["memory"]["records"] == ["r1"] and episode["memory_snapshot_hash"] == "abc"


def test_hidden_failures_show_only_number_and_kind():
    problem = load_problem("672/A")
    assert render_evidence(hidden_failure(), problem) == "Your program passed all samples but failed hidden test 8: wrong answer."
    assert render_evidence(hidden_failure(kind="runtime_error"), problem).endswith("runtime error (IndexError at line 6).")


def test_sample_evidence_shows_input_output_and_expected():
    text = render_evidence(sample_failure(), load_problem("672/A"))
    assert text == "Sample 1: wrong answer.\nInput:\n3\nYour program printed:\n123\n3\nExpected:\n3"
    assert "Your program printed nothing." in render_evidence(sample_failure(stdout=""), load_problem("672/A"))


def test_long_output_is_truncated():
    assert truncate("x" * 5000).endswith("… (truncated)") and len(truncate("x" * 5000)) <= MAX_CHARS + 20
    assert truncate("\n".join(str(i) for i in range(100))).count("\n") == 20


@pytest.mark.parametrize("split", ["train", "dev"])
def test_no_statement_part_leaks_a_hidden_output(exporter, split):
    leaks = {}
    for problem_id in problem_ids(split):
        problem = load_problem(problem_id)
        instruction = render_instruction(problem, render_evidence(hidden_failure(), problem), "try again")
        found = exporter.hidden_output_leaks(instruction, problem)
        if found:
            leaks[problem_id] = found
    assert leaks == {}


def test_a_tampered_saved_program_is_an_infrastructure_error(tmp_path):
    import hashlib

    from tagent.episode.loop import read_trial

    trial = tmp_path / "trial"
    (trial / "verifier").mkdir(parents=True)
    (trial / "agent").mkdir()
    (trial / "result.json").write_text(json.dumps({"exception_info": None}))
    verified = hashlib.sha256(b"print(2)\n").hexdigest()
    (trial / "verifier" / "result.json").write_text(json.dumps({"passed": False, "program_sha256": verified, "failure": {}}))
    (trial / "agent" / "rewritten_solution.py").write_text("print(2)\n")
    assert read_trial(trial)["program"] == "print(2)\n"
    (trial / "agent" / "rewritten_solution.py").write_text("print(1)\n")
    with pytest.raises(InfrastructureError, match="differs"):
        read_trial(trial)


def test_log_tampering_is_an_infrastructure_error(tmp_path):
    from tagent.episode.loop import read_trial

    trial = tmp_path / "trial"
    (trial / "verifier").mkdir(parents=True)
    (trial / "agent").mkdir()
    (trial / "result.json").write_text(json.dumps({"exception_info": None}))
    (trial / "verifier" / "result.json").write_text(
        json.dumps({"passed": False, "failure": {"kind": "log_tampering", "paths": ["/logs/agent/x"]}})
    )
    with pytest.raises(InfrastructureError, match="wrote into /logs"):
        read_trial(trial)


def test_failed_job_folder_is_set_aside_for_the_retry(tmp_path):
    from tagent.episode.loop import set_aside_failed_job

    assert set_aside_failed_job(tmp_path, "job_r01") is None
    (tmp_path / "job_r01").mkdir()
    (tmp_path / "job_r01" / "lock.json").write_text("{}")
    first = set_aside_failed_job(tmp_path, "job_r01")
    (tmp_path / "job_r01").mkdir()
    second = set_aside_failed_job(tmp_path, "job_r01")
    assert [first.name, second.name] == ["job_r01.failed-1", "job_r01.failed-2"]
    assert (first / "lock.json").exists() and not (tmp_path / "job_r01").exists()


def test_student_routing_reaches_the_harbor_command(tmp_path, monkeypatch):
    import subprocess

    from tagent.episode.loop import EpisodeConfig, HarborTrialRunner, InfrastructureError

    seen = {}

    def fake_run(command, **kwargs):
        seen["command"] = command
        return subprocess.CompletedProcess(command, 1, "", "stop here")

    monkeypatch.setattr(subprocess, "run", fake_run)
    config = EpisodeConfig(run_id="r", condition="A1-0", student_model="m", student_quantizations=("bf16", "fp16", "fp8"))
    with pytest.raises(InfrastructureError):
        HarborTrialRunner(tmp_path, config, tmp_path / "overlay.yaml").run(tmp_path, "job")
    assert "quantizations=bf16,fp16,fp8" in seen["command"]
    assert not any(str(a).startswith("provider=") for a in seen["command"])



def test_student_agent_parses_quantizations(tmp_path):
    from tagent.agents.rewrite_student import RewriteStudent

    agent = RewriteStudent(logs_dir=tmp_path, model_name="m", quantizations="bf16,fp16,fp8")
    assert agent.quantizations == ("bf16", "fp16", "fp8")
    assert RewriteStudent(logs_dir=tmp_path, model_name="m").quantizations is None
