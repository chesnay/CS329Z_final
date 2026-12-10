"""Run many episodes in parallel and resume after interruption (build plan W9).

- Jobs are (problem, starter, condition, repetition). Their order is shuffled
  with a recorded seed, so conditions are interleaved in time and drift in
  providers or load affects them alike.
- Up to ``workers`` episodes run at once.
- An episode's rounds are buffered and written to the trace together with its
  episode record only when it finishes, so the trace never holds a partial
  episode. Resuming skips every episode that has an episode record.
- Infrastructure failures (Harbor, verifier, model or provider errors) are
  logged to ``failures.jsonl`` and the episode is retried from the start, up
  to ``max_retries`` times. They are never recorded as outcomes.
"""

from __future__ import annotations

import asyncio
import json
import random
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Awaitable, Callable

from tagent.episode.trace import finished_episodes
from tagent.episode.trace import episode_id as make_episode_id
from tagent.models.client import ModelCallError


@dataclass(frozen=True)
class Job:
    problem_id: str
    starter_id: str
    condition: str
    repetition: int


class EpisodeBuffer:
    """Collects one episode's records; written only if the episode finishes."""

    def __init__(self):
        self.rounds: list[dict[str, Any]] = []
        self.episode: dict[str, Any] | None = None

    def write_round(self, record: dict[str, Any]) -> None:
        self.rounds.append(record)

    def write_episode(self, record: dict[str, Any]) -> None:
        self.episode = record


def make_jobs(
    starters: list[dict[str, Any]], conditions: list[str], ranks: int, repetitions: int, seed: int
) -> list[Job]:
    jobs = [
        Job(row["problem_id"], str(row["submission_id"]), condition, repetition)
        for row in starters
        if row["rank"] <= ranks
        for condition in conditions
        for repetition in range(1, repetitions + 1)
    ]
    jobs.sort(key=lambda job: (job.problem_id, job.starter_id, job.condition, job.repetition))
    random.Random(seed).shuffle(jobs)
    return jobs


def _log(path: Path, record: dict[str, Any]) -> None:
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")


async def run_jobs(
    jobs: list[Job],
    *,
    run_id: str,
    writer,
    run_dir: Path,
    episode_fn: Callable[[Job, EpisodeBuffer], Awaitable[dict[str, Any]]],
    workers: int,
    max_retries: int = 2,
    infrastructure_errors: tuple[type[BaseException], ...] = (),
) -> dict[str, Any]:
    """Run every unfinished job. ``episode_fn`` runs one episode into a buffer."""
    run_dir = Path(run_dir)
    done = finished_episodes(run_dir / "trace.jsonl")
    pending = [
        job for job in jobs
        if make_episode_id(run_id, job.problem_id, job.starter_id, job.condition, job.repetition) not in done
    ]
    errors = tuple(infrastructure_errors) + (ModelCallError,)
    semaphore = asyncio.Semaphore(workers)
    counts = {"skipped_finished": len(jobs) - len(pending), "finished": 0, "failed": 0, "retries": 0}
    started = time.monotonic()

    async def one(job: Job) -> None:
        async with semaphore:
            for attempt in range(1, max_retries + 2):
                buffer = EpisodeBuffer()
                try:
                    await episode_fn(job, buffer)
                except errors as error:
                    _log(run_dir / "failures.jsonl", {
                        "job": job.__dict__, "attempt": attempt,
                        "error": f"{type(error).__name__}: {error}"[:2000], "at": time.time(),
                    })
                    if attempt <= max_retries:
                        counts["retries"] += 1
                        continue
                    counts["failed"] += 1
                    return
                for record in buffer.rounds:
                    writer.write_round(record)
                writer.write_episode(buffer.episode)
                counts["finished"] += 1
                return

    await asyncio.gather(*(one(job) for job in pending))
    counts["seconds"] = round(time.monotonic() - started, 1)
    return counts


def summarize(trace_path: Path) -> dict[str, Any]:
    """Per condition: episodes, solved, rounds, fallbacks, cost. Descriptive only."""
    from tagent.episode.trace import read_trace

    by_condition: dict[str, dict[str, Any]] = {}
    for record in read_trace(trace_path):
        entry = by_condition.setdefault(record["condition"], {
            "episodes": 0, "solved": 0, "rounds": 0, "fallback_rounds": 0, "teacher_attempts": 0,
            "timeout_rounds": 0, "cost_usd": 0.0,
        })
        if record["type"] == "episode":
            entry["episodes"] += 1
            entry["solved"] += int(record["solved"])
            entry["cost_usd"] += sum(role.get("cost_usd", 0.0) for role in record["totals"].values())
        else:
            entry["rounds"] += 1
            entry["fallback_rounds"] += int(record["fallback"])
            entry["teacher_attempts"] += len(record["teacher_attempts"])
            failure = (record.get("verifier_result") or {}).get("failure") or {}
            entry["timeout_rounds"] += int(failure.get("kind") == "timeout")
    for entry in by_condition.values():
        entry["solved_rate"] = round(entry["solved"] / entry["episodes"], 3) if entry["episodes"] else None
        entry["cost_usd"] = round(entry["cost_usd"], 4)
        # Timeouts depend partly on machine load (1 CPU per container); reported per condition.
        entry["timeout_rate"] = round(entry["timeout_rounds"] / entry["rounds"], 3) if entry["rounds"] else None
    return by_condition
