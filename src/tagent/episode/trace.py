"""Experimental traces (build plan W7; DECISIONS P7, handover D11).

JSON Lines are the record of truth during runs. Each run directory holds:

- ``manifest.json``: run configuration, written once at the start;
- ``trace.jsonl``: one ``round`` record per feedback round and one
  ``episode`` record when an episode ends.

A separate exporter (``to_atif``) turns an episode into one ATIF-v1.7
trajectory validated against Harbor's schema; it is off the critical path and
can be run after the fact, because the JSON Lines hold everything it needs.

Records never contain API keys or environment values: model calls are stored
as ``Reply.as_record()`` from the model client, which holds only the request
fields that define a condition.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any

SCHEMA = "tagent-trace-v1"

# Fields every record must carry (handover D11; TEST_PLAN.md §12).
KEY_FIELDS = ("run_id", "episode_id", "problem_id", "starter_id", "split", "condition", "repetition")
ROUND_FIELDS = KEY_FIELDS + (
    "round",
    "student_instruction",  # full text the student received
    "program_before",  # the program the student started this round from
    "student_calls",  # model-call records of the student
    "program_after",  # program after the student's reply (None if none extracted)
    "verifier_result",  # structured result (W1b)
    "evidence",  # rendered evidence block shown to student and teacher
    "teacher_diagnosis",  # teacher step 1: {diagnosis, tries: [{prompt, call, ...}]}; None in A1-0
    "teacher_attempts",  # teacher step 2: list of {attempt, prompt, call, gatekeeper: {votes, decision}}
    "delivered_feedback",  # text the student receives next round
    "fallback",  # True when "try again" replaced exhausted feedback
    "memory",  # {snapshot_hash, records: [...], lessons: [...]} or None
    "seconds",
)
EPISODE_FIELDS = KEY_FIELDS + (
    "rounds_run",
    "solved",
    "solved_round",
    "round_limit",
    "totals",  # per role: calls, prompt/completion/reasoning tokens, cost, attempts
    "memory_snapshot_hash",
    "code_version",  # code_fingerprint(): commit and code_sha256
)


def episode_id(run_id: str, problem_id: str, starter_id: str, condition: str, repetition: int) -> str:
    return f"{run_id}:{problem_id}:{starter_id}:{condition}:r{repetition}"


def code_version(project_root: str | Path) -> str | None:
    """The commit checked out, read from .git files without running Git."""
    git = Path(project_root) / ".git"
    try:
        head = (git / "HEAD").read_text(encoding="utf-8").strip()
    except OSError:
        return None
    if not head.startswith("ref: "):
        return head
    ref = head[5:]
    path = git / ref
    if path.is_file():
        return path.read_text(encoding="utf-8").strip()
    packed = git / "packed-refs"
    if packed.is_file():
        for line in packed.read_text(encoding="utf-8").splitlines():
            if line.endswith(" " + ref):
                return line.split(" ", 1)[0]
    return None


# Files whose content defines how an episode runs. Their hash identifies the
# code that actually ran, including uncommitted changes.
FINGERPRINT_PATHS = (
    "src/tagent",
    "data/example_code/export_harbor_task.py",
    "scripts/run_episode.py",
    "configs/models.json",
)


def code_fingerprint(project_root: str | Path) -> dict[str, Any]:
    """The checked-out commit plus a hash of the code that runs episodes.

    ``code_sha256`` covers every .py and .json file under FINGERPRINT_PATHS, so
    two episodes with the same hash ran the same code, committed or not.
    Comparing it with the hash of a clean checkout of ``commit`` shows whether
    uncommitted changes were present. No Git command is run.
    """
    import hashlib

    root = Path(project_root)
    digest = hashlib.sha256()
    for relative in FINGERPRINT_PATHS:
        path = root / relative
        if path.is_file():
            files = [path]
        else:
            files = sorted(
                p for p in path.rglob("*")
                if p.is_file() and p.suffix in (".py", ".json") and "__pycache__" not in p.parts
            )
        for file in files:
            digest.update(str(file.relative_to(root)).encode())
            digest.update(file.read_bytes())
    return {"commit": code_version(root), "code_sha256": digest.hexdigest()}


class TraceWriter:
    """Appends checked records to ``trace.jsonl`` in a run directory."""

    def __init__(self, run_dir: str | Path):
        self.run_dir = Path(run_dir)
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self.path = self.run_dir / "trace.jsonl"

    def write_manifest(self, manifest: dict[str, Any]) -> None:
        path = self.run_dir / "manifest.json"
        if path.exists():
            raise FileExistsError(f"{path} exists; a run directory is written once")
        record = {"schema": SCHEMA, "created": _now(), **manifest}
        path.write_text(json.dumps(record, indent=2, ensure_ascii=False, default=str) + "\n", encoding="utf-8")

    def write_round(self, record: dict[str, Any]) -> None:
        self._write("round", ROUND_FIELDS, record)

    def write_episode(self, record: dict[str, Any]) -> None:
        self._write("episode", EPISODE_FIELDS, record)

    def _write(self, kind: str, required: tuple[str, ...], record: dict[str, Any]) -> None:
        missing = [name for name in required if name not in record]
        if missing:
            raise ValueError(f"{kind} record is missing {missing}")
        line = json.dumps({"schema": SCHEMA, "type": kind, "written": _now(), **record}, ensure_ascii=False, default=str)
        with open(self.path, "a", encoding="utf-8") as handle:
            handle.write(line + "\n")
            handle.flush()
            os.fsync(handle.fileno())


def read_trace(path: str | Path) -> list[dict[str, Any]]:
    with open(path, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def finished_episodes(path: str | Path) -> set[str]:
    """Episode IDs with an episode record, used by the runner to resume."""
    if not Path(path).exists():
        return set()
    return {record["episode_id"] for record in read_trace(path) if record.get("type") == "episode"}


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


# --- ATIF export (P7) ---------------------------------------------------------


def _calls_by_role(rounds: list[dict[str, Any]]) -> dict[str, list[tuple[int, dict[str, Any], str]]]:
    """(round, call record, prompt) per role, in order."""
    calls: dict[str, list[tuple[int, dict[str, Any], str]]] = {"student": [], "teacher": [], "gatekeeper": []}
    for record in rounds:
        number = record["round"]
        for call in record.get("student_calls") or []:
            calls["student"].append((number, call, record["student_instruction"]))
        for attempt in (record.get("teacher_diagnosis") or {}).get("tries") or []:
            calls["teacher"].append((number, attempt["call"], attempt["prompt"]))
        for attempt in record.get("teacher_attempts") or []:
            calls["teacher"].append((number, attempt["call"], attempt["prompt"]))
            for vote in (attempt.get("gatekeeper") or {}).get("votes") or []:
                calls["gatekeeper"].append((number, vote["call"], vote["prompt"]))
    return calls


def to_atif(episode: dict[str, Any], rounds: list[dict[str, Any]]):
    """One ATIF-v1.7 trajectory for an episode, validated by Harbor's models.

    The episode trajectory has one system step per round (verifier result and
    delivered feedback). Teacher, Gatekeeper, and student are embedded
    sub-agent trajectories with a user step (prompt) and an agent step (reply)
    per model call. Research fields go in ``extra``.
    """
    from harbor.models.trajectories.agent import Agent
    from harbor.models.trajectories.final_metrics import FinalMetrics
    from harbor.models.trajectories.metrics import Metrics
    from harbor.models.trajectories.step import Step
    from harbor.models.trajectories.trajectory import Trajectory

    key = {name: episode[name] for name in KEY_FIELDS}
    subagents = []
    for role, calls in _calls_by_role(rounds).items():
        if not calls:
            continue
        steps = []
        for number, call, prompt in calls:
            settings = call.get("settings") or {}
            steps.append(Step(step_id=len(steps) + 1, source="user", message=prompt, extra={"round": number}))
            steps.append(
                Step(
                    step_id=len(steps) + 1,
                    source="agent",
                    model_name=settings.get("model_id"),
                    reasoning_effort=settings.get("reasoning_effort"),
                    message=call.get("text") or "",
                    llm_call_count=call.get("attempts") or 1,
                    metrics=Metrics(
                        prompt_tokens=call.get("prompt_tokens"),
                        completion_tokens=call.get("completion_tokens"),
                        cost_usd=call.get("cost_usd"),
                        extra={
                            "reasoning_tokens": call.get("reasoning_tokens"),
                            "provider_served": call.get("provider_served"),
                            "latency_sec": call.get("latency_sec"),
                        },
                    ),
                    extra={"round": number, "role": role},
                )
            )
        subagents.append(
            Trajectory(
                trajectory_id=f"{episode['episode_id']}:{role}",
                agent=Agent(name=f"tagent-{role}", version="1", model_name=(calls[0][1].get("settings") or {}).get("model_id")),
                steps=steps,
            )
        )
    steps = []
    for record in rounds:
        message = json.dumps(
            {"verifier_result": record["verifier_result"], "delivered_feedback": record["delivered_feedback"]},
            ensure_ascii=False,
        )
        steps.append(
            Step(
                step_id=len(steps) + 1,
                source="system",
                message=message,
                extra={"round": record["round"], "fallback": record["fallback"], "memory": record["memory"]},
            )
        )
    totals = episode.get("totals") or {}
    return Trajectory(
        trajectory_id=episode["episode_id"],
        agent=Agent(name="tagent-a1-loop", version="1"),
        steps=steps,
        subagent_trajectories=subagents or None,
        final_metrics=FinalMetrics(
            total_prompt_tokens=sum(role.get("prompt_tokens", 0) for role in totals.values()),
            total_completion_tokens=sum(role.get("completion_tokens", 0) for role in totals.values()),
            total_cost_usd=sum(role.get("cost_usd", 0.0) for role in totals.values()),
            total_steps=len(steps),
        ),
        extra={**key, "solved": episode["solved"], "solved_round": episode["solved_round"],
               "memory_snapshot_hash": episode["memory_snapshot_hash"], "code_version": episode["code_version"]},
    )
