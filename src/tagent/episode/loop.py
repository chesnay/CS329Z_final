"""One A1 teaching episode (build plan W1; handover D1, D2, D4; DECISIONS P4, P6).

A Python loop runs one Harbor trial per round. Round 1 starts from the
starter's stored verifier result (W5). In each round:

1. feedback: "try again" in A1-0; otherwise the teacher writes a draft, the
   Gatekeeper screens it, and after a rejection the teacher retries with its
   draft and the fixed message, up to ``max_attempts``; if every attempt is
   rejected the student receives "try again" (fallback);
2. the task is exported with the student's current program and the P6
   instruction (statement, result of the last run, feedback);
3. one Harbor trial runs the student (``RewriteStudent``) and the verifier;
4. the round is traced; the episode stops on a pass or after ``round_limit``.

Memory conditions (A1-R, A1-L, A1-2, A1-P) take a memory provider (W8), called
every round with the current failure kind and program, since both change
between rounds; its rendered section goes to the teacher and its item IDs and
snapshot hash go to the trace.

Infrastructure failures (Harbor error, missing verifier result, an agent
exception) raise ``InfrastructureError`` and leave no episode record, so the
runner can retry the episode; they are never counted as outcomes.
"""

from __future__ import annotations

import asyncio
import glob
import json
import os
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

from tagent.agents.gatekeeper import gatekeeper_statement
from tagent.agents.teacher import PastRound, TeacherContext
from tagent.episode.evidence import render_evidence
from tagent.episode.instruction import render_instruction, statement_part
from tagent.episode.trace import episode_id as make_episode_id

FALLBACK_FEEDBACK = "try again"
CONDITIONS = ("A1-0", "A1-1", "A1-R", "A1-L", "A1-2", "A1-P")
TEACHER_CONDITIONS = CONDITIONS[1:]
MEMORY_CONDITIONS = ("A1-R", "A1-L", "A1-2", "A1-P")
PROJECT_ROOT = Path(__file__).resolve().parents[3]
STUDENT_AGENT = "tagent.agents.rewrite_student:RewriteStudent"


class InfrastructureError(RuntimeError):
    """A failure of the machinery, not an experimental outcome."""


@dataclass(frozen=True)
class EpisodeConfig:
    run_id: str
    condition: str
    student_model: str
    student_temperature: float = 0.7
    student_provider: str | None = None
    student_quantizations: tuple[str, ...] | None = None  # P1: open-weight precision restriction
    round_limit: int = 5
    max_attempts: int = 3
    hardened: bool = True  # W6: pinned image, program as nobody, hardened container

    def __post_init__(self):
        if self.condition not in CONDITIONS:
            raise ValueError(f"unknown condition {self.condition!r}")


@dataclass(frozen=True)
class Starter:
    problem_id: str
    submission_id: str
    split: str
    source: str
    round1_result: dict[str, Any]

    @classmethod
    def from_row(cls, row: dict[str, Any]) -> "Starter":
        return cls(row["problem_id"], str(row["submission_id"]), row["split"], row["source"], row["round1_result"])


class TrialRunner(Protocol):
    def run(self, task_dir: Path, job_name: str) -> Path: ...


def set_aside_failed_job(jobs_dir: Path, job_name: str) -> Path | None:
    """Rename a job folder left by a failed attempt, so a retry starts clean.

    Harbor refuses to reuse a job folder whose lock differs, so without this
    every retry of a round fails once its first attempt failed. The old folder
    is kept as ``JOB.failed-N`` for inspection; it never holds a finished
    episode, because the runner writes episodes only when they complete.
    """
    old = Path(jobs_dir) / job_name
    if not old.exists():
        return None
    n = 1
    while (target := old.with_name(f"{job_name}.failed-{n}")).exists():
        n += 1
    old.rename(target)
    return target


class HarborTrialRunner:
    """Runs one Harbor trial: the student agent, then the verifier, network off."""

    def __init__(self, jobs_dir: Path, config: EpisodeConfig, overlay: Path):
        self.jobs_dir, self.config, self.overlay = Path(jobs_dir), config, Path(overlay)

    def run(self, task_dir: Path, job_name: str) -> Path:
        set_aside_failed_job(self.jobs_dir, job_name)
        command = [
            "uv", "run", "--no-sync", "harbor", "run",
            "--path", str(task_dir),
            "--agent", STUDENT_AGENT,
            "--model", self.config.student_model,
            "--agent-kwarg", f"temperature={self.config.student_temperature}",
            "--extra-docker-compose", str(self.overlay),
            "--n-attempts", "1",
            "--n-concurrent", "1",
            "--job-name", job_name,
            "--jobs-dir", str(self.jobs_dir),
            "--yes",
            "--quiet",
        ]
        routing = []
        if self.config.student_provider:
            routing += ["--agent-kwarg", f"provider={self.config.student_provider}"]
        if self.config.student_quantizations:
            routing += ["--agent-kwarg", "quantizations=" + ",".join(self.config.student_quantizations)]
        at = command.index("--extra-docker-compose")
        command[at:at] = routing
        env = os.environ.copy()
        env["PYTHONPATH"] = str(PROJECT_ROOT / "src")
        completed = subprocess.run(command, cwd=PROJECT_ROOT, env=env, capture_output=True, text=True)
        if completed.returncode != 0:
            raise InfrastructureError(f"harbor failed for {job_name}: {completed.stderr[-1500:]}")
        trials = [Path(p) for p in glob.glob(str(self.jobs_dir / job_name / "*")) if os.path.isdir(p)]
        if len(trials) != 1:
            raise InfrastructureError(f"expected one trial in {job_name}, found {len(trials)}")
        return trials[0]


def read_trial(trial_dir: Path) -> dict[str, Any]:
    """Verifier result, the student's program, and its model calls."""
    trial_dir = Path(trial_dir)
    summary = json.loads((trial_dir / "result.json").read_text(encoding="utf-8"))
    exception = (summary.get("exception_info") or {}).get("exception_type")
    if exception:
        raise InfrastructureError(f"trial {trial_dir.name} raised {exception}")
    result_path = trial_dir / "verifier" / "result.json"
    if not result_path.is_file():
        raise InfrastructureError(f"trial {trial_dir.name} has no verifier result")
    program_path = trial_dir / "agent" / "rewritten_solution.py"
    result = json.loads(result_path.read_text(encoding="utf-8"))
    failure = result.get("failure") or {}
    if failure.get("kind") == "log_tampering":
        # Never an outcome: flagged for researcher review (SECURITY.md §16).
        raise InfrastructureError(f"trial {trial_dir.name}: the program wrote into /logs: {failure.get('paths')}")
    # The saved program must be the one the verifier ran: on macOS the program
    # can write into the log folder (build plan W6), so tampering is detected.
    expected = result.get("program_sha256")
    if expected and program_path.is_file():
        import hashlib

        if hashlib.sha256(program_path.read_bytes()).hexdigest() != expected:
            raise InfrastructureError(f"trial {trial_dir.name}: saved program differs from the program verified")
    transcript_path = trial_dir / "agent" / "rewrite.json"
    transcript = json.loads(transcript_path.read_text(encoding="utf-8")) if transcript_path.is_file() else []
    return {
        "result": result,
        "program": program_path.read_text(encoding="utf-8") if program_path.is_file() else None,
        "calls": [entry["call"] for entry in transcript if "call" in entry],
        "trial_dir": str(trial_dir),
    }


def prepare_task(
    exporter, problem: dict[str, Any], starter: Starter, program: str, instruction: str, root: Path, hardened: bool = True
) -> Path:
    """Export the task, then write this round's instruction and program into it."""
    name = f"{problem['id'].replace('/', '_')}__{starter.submission_id}"
    task_dir = Path(root) / starter.split / name
    exporter.export_harbor_task(
        problem["id"], starter.submission_id, str(task_dir), allow_test=(starter.split == "test"), hardened=hardened
    )
    (task_dir / "instruction.md").write_text(instruction, encoding="utf-8")
    (task_dir / "environment" / "solution.py").write_text(program, encoding="utf-8")
    return task_dir


def _add(totals: dict[str, dict[str, float]], role: str, call: dict[str, Any]) -> None:
    entry = totals.setdefault(
        role, {"calls": 0, "prompt_tokens": 0, "completion_tokens": 0, "reasoning_tokens": 0, "cost_usd": 0.0, "attempts": 0}
    )
    entry["calls"] += 1
    entry["prompt_tokens"] += call.get("prompt_tokens") or 0
    entry["completion_tokens"] += call.get("completion_tokens") or 0
    entry["reasoning_tokens"] += call.get("reasoning_tokens") or 0
    entry["cost_usd"] += call.get("cost_usd") or 0.0
    entry["attempts"] += call.get("attempts") or 1


MAX_DIAGNOSIS_TRIES = 2


async def diagnose(teacher, context, call_prefix):
    """Teacher step 1, identical in every teacher condition. Unreadable replies are retried once."""
    tries = []
    for number in range(1, MAX_DIAGNOSIS_TRIES + 1):
        result = await teacher.diagnose(context, call_name=f"{call_prefix}_diagnosis_t{number}")
        tries.append(result)
        if not result["malformed"]:
            break
    return {"diagnosis": tries[-1]["diagnosis"], "tries": tries}


async def feedback_for_round(config, teacher, gatekeeper, problem, context, call_prefix, diagnosis):
    """The delivered feedback, whether it was a fallback, and every attempt (teacher step 2)."""
    if config.condition == "A1-0":
        return FALLBACK_FEEDBACK, False, []
    attempts, draft, malformed = [], None, False
    for number in range(1, config.max_attempts + 1):
        result = await teacher.attempt(
            context, call_name=f"{call_prefix}_teacher_a{number}", diagnosis=diagnosis,
            rejected_draft=draft, malformed=malformed,
        )
        record = {
            "attempt": number,
            "prompt": result["prompt"],
            "prompt_version": result["prompt_version"],
            "call": result["call"],
            "parsed": result["parsed"],
            "malformed": result["malformed"],
            "gatekeeper": None,
        }
        attempts.append(record)
        if result["malformed"]:
            draft, malformed = result["call"].get("text") or "", True
            continue
        feedback = result["parsed"]["feedback"]
        decision = await gatekeeper.screen(
            statement=gatekeeper_statement(problem),
            program=context.program,
            evidence=context.evidence,
            feedback=feedback,
            call_name=f"{call_prefix}_gatekeeper_a{number}",
        )
        record["gatekeeper"] = decision.as_record()
        if decision.accepted:
            return feedback, False, attempts
        draft, malformed = feedback, False
    return FALLBACK_FEEDBACK, True, attempts


async def run_episode(
    config: EpisodeConfig,
    problem: dict[str, Any],
    starter: Starter,
    repetition: int,
    *,
    writer,
    runner: TrialRunner,
    exporter,
    work_dir: Path,
    teacher=None,
    gatekeeper=None,
    memory_provider=None,
    code_version: dict[str, Any] | None = None,
    leak_check=None,
) -> dict[str, Any]:
    """Run one episode, trace every round, and return the episode record."""
    if config.condition in TEACHER_CONDITIONS and (teacher is None or gatekeeper is None):
        raise ValueError(f"{config.condition} needs a teacher and a Gatekeeper")
    if config.condition in MEMORY_CONDITIONS and memory_provider is None:
        raise ValueError(f"{config.condition} needs a memory provider (build plan W8)")
    if config.condition not in MEMORY_CONDITIONS and memory_provider is not None:
        raise ValueError(f"{config.condition} must not receive memory")
    if memory_provider is not None and getattr(memory_provider, "condition", config.condition) != config.condition:
        raise ValueError("the memory provider was built for a different condition")
    if leak_check is not None and leak_check(statement_part(problem), problem):
        raise InfrastructureError(f"{problem['id']}: the statement part contains a hidden expected output")

    eid = make_episode_id(config.run_id, problem["id"], starter.submission_id, config.condition, repetition)
    safe = eid.replace(":", "__").replace("/", "_")
    key = {
        "run_id": config.run_id, "episode_id": eid, "problem_id": problem["id"],
        "starter_id": starter.submission_id, "split": starter.split,
        "condition": config.condition, "repetition": repetition,
    }
    program, result = starter.source, starter.round1_result
    evidence = render_evidence(result, problem)
    history: list[PastRound] = []
    totals: dict[str, dict[str, float]] = {}
    solved_round = None
    rounds_run = 0
    for number in range(1, config.round_limit + 1):
        started = time.monotonic()
        context = TeacherContext(problem=problem, program=program, evidence=evidence, history=list(history))
        diagnosis_record, memory = None, None
        if config.condition in TEACHER_CONDITIONS:
            diagnosis_record = await diagnose(teacher, context, f"{safe}_r{number}")
        if memory_provider is not None:
            kind = ((result or {}).get("failure") or {}).get("kind") or "unknown"
            # Retrieval is keyed on the diagnosis; the evidence stands in if it was unreadable.
            query = diagnosis_record["diagnosis"] or evidence
            memory = memory_provider(problem, f"{eid}:r{number}", kind, program, query)
            context.memory = memory["text"]
        feedback, fallback, attempts = await feedback_for_round(
            config, teacher, gatekeeper, problem, context, f"{safe}_r{number}",
            diagnosis_record["diagnosis"] if diagnosis_record else None,
        )
        instruction = render_instruction(problem, evidence, feedback)
        task_dir = prepare_task(
            exporter, problem, starter, program, instruction, Path(work_dir) / safe / f"round_{number:02d}", config.hardened
        )
        trial = read_trial(await asyncio.to_thread(runner.run, task_dir, f"{safe}_r{number:02d}"))
        rounds_run = number
        for attempt in (diagnosis_record or {}).get("tries") or []:
            _add(totals, "teacher", attempt["call"])
        for attempt in attempts:
            _add(totals, "teacher", attempt["call"])
            for vote in (attempt.get("gatekeeper") or {}).get("votes") or []:
                _add(totals, "gatekeeper", vote["call"])
        for call in trial["calls"]:
            _add(totals, "student", call)
        writer.write_round(
            {
                **key,
                "round": number,
                "student_instruction": instruction,
                "program_before": program,
                "student_calls": trial["calls"],
                "program_after": trial["program"],
                "verifier_result": trial["result"],
                "evidence": evidence,
                "teacher_diagnosis": diagnosis_record,
                "teacher_attempts": attempts,
                "delivered_feedback": feedback,
                "fallback": fallback,
                "memory": memory,
                "trial_dir": trial["trial_dir"],
                "seconds": round(time.monotonic() - started, 2),
            }
        )
        history.append(PastRound(program=program, evidence=evidence, feedback=feedback, fallback=fallback))
        if trial["result"].get("passed"):
            solved_round = number
            break
        # A round with no extracted program leaves the previous program in place.
        program = trial["program"] if trial["program"] is not None else program
        result = trial["result"]
        evidence = render_evidence(result, problem)
    episode = {
        **key,
        "rounds_run": rounds_run,
        "solved": solved_round is not None,
        "solved_round": solved_round,
        "round_limit": config.round_limit,
        "totals": totals,
        "memory_snapshot_hash": memory_provider.snapshot.content_sha256 if memory_provider is not None else None,
        "code_version": code_version,
    }
    writer.write_episode(episode)
    return episode
