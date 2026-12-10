"""The parallel runner: job order, resume, and infrastructure retries (W9).

    uv run pytest tests/test_runner.py -v
"""

import asyncio

from tagent.episode.loop import InfrastructureError
from tagent.episode.runner import EpisodeBuffer, Job, make_jobs, run_jobs, summarize
from tagent.episode.trace import TraceWriter, episode_id, read_trace

STARTERS = [
    {"problem_id": p, "submission_id": s, "rank": r}
    for p in ("1/A", "2/B") for r, s in ((1, f"{p}-s1"), (2, f"{p}-s2"), (3, f"{p}-s3"))
]


def test_jobs_cover_ranks_conditions_and_repetitions_in_a_seeded_order():
    jobs = make_jobs(STARTERS, ["A1-0", "A1-1"], ranks=2, repetitions=2, seed=7)
    assert len(jobs) == 2 * 2 * 2 * 2
    assert {job.starter_id for job in jobs} == {"1/A-s1", "1/A-s2", "2/B-s1", "2/B-s2"}
    assert jobs == make_jobs(list(reversed(STARTERS)), ["A1-0", "A1-1"], 2, 2, seed=7)
    assert jobs != make_jobs(STARTERS, ["A1-0", "A1-1"], 2, 2, seed=8)
    first_half = {job.condition for job in jobs[:4]}
    assert first_half == {"A1-0", "A1-1"}  # conditions interleaved, not blocked


def record(job, solved=True):
    eid = episode_id("run", job.problem_id, job.starter_id, job.condition, job.repetition)
    key = {"run_id": "run", "episode_id": eid, "problem_id": job.problem_id, "starter_id": job.starter_id,
           "split": "dev", "condition": job.condition, "repetition": job.repetition}
    round_record = {**key, "round": 1, "student_instruction": "", "program_before": "", "student_calls": [],
                    "program_after": None, "verifier_result": {"passed": solved}, "evidence": "",
                    "teacher_diagnosis": None, "teacher_attempts": [], "delivered_feedback": "try again", "fallback": False,
                    "memory": None, "seconds": 1.0}
    episode = {**key, "rounds_run": 1, "solved": solved, "solved_round": 1 if solved else None, "round_limit": 5,
               "totals": {"student": {"cost_usd": 0.001}}, "memory_snapshot_hash": None, "code_version": None}
    return round_record, episode


def run(tmp_path, jobs, episode_fn, max_retries=2):
    writer = TraceWriter(tmp_path)
    return asyncio.run(run_jobs(jobs, run_id="run", writer=writer, run_dir=tmp_path, episode_fn=episode_fn,
                                workers=3, max_retries=max_retries, infrastructure_errors=(InfrastructureError,)))


def test_finished_episodes_are_written_whole_and_skipped_on_resume(tmp_path):
    jobs = make_jobs(STARTERS, ["A1-0"], ranks=1, repetitions=1, seed=1)
    calls = []

    async def ok(job, buffer: EpisodeBuffer):
        calls.append(job)
        round_record, episode = record(job)
        buffer.write_round(round_record)
        buffer.write_episode(episode)

    assert run(tmp_path, jobs, ok)["finished"] == 2
    counts = run(tmp_path, jobs, ok)
    assert counts["skipped_finished"] == 2 and counts["finished"] == 0 and len(calls) == 2
    assert [r["type"] for r in read_trace(tmp_path / "trace.jsonl")] == ["round", "episode"] * 2


def test_infrastructure_failures_retry_and_never_write_partial_episodes(tmp_path):
    job = Job("1/A", "1/A-s1", "A1-0", 1)
    attempts = []

    async def flaky(job, buffer):
        attempts.append(1)
        round_record, episode = record(job)
        buffer.write_round(round_record)
        if len(attempts) < 3:
            raise InfrastructureError("harbor hiccup")
        buffer.write_episode(episode)

    counts = run(tmp_path, [job], flaky)
    assert counts["finished"] == 1 and counts["retries"] == 2
    assert len(read_trace(tmp_path / "trace.jsonl")) == 2  # one round and one episode, no leftovers
    assert len(read_trace(tmp_path / "failures.jsonl")) == 2


def test_a_job_that_keeps_failing_is_logged_not_traced(tmp_path):
    async def broken(job, buffer):
        buffer.write_round(record(job)[0])
        raise InfrastructureError("down")

    counts = run(tmp_path, [Job("1/A", "1/A-s1", "A1-0", 1)], broken, max_retries=1)
    assert counts["failed"] == 1 and not (tmp_path / "trace.jsonl").exists()


def test_other_errors_are_not_swallowed(tmp_path):
    async def bug(job, buffer):
        raise KeyError("a software defect")

    try:
        run(tmp_path, [Job("1/A", "1/A-s1", "A1-0", 1)], bug)
    except KeyError:
        pass
    else:
        raise AssertionError("a software defect must stop the run")


def test_summary_by_condition(tmp_path):
    jobs = [Job("1/A", "1/A-s1", "A1-0", 1), Job("1/A", "1/A-s1", "A1-1", 1)]

    async def mixed(job, buffer):
        round_record, episode = record(job, solved=job.condition == "A1-1")
        buffer.write_round(round_record)
        buffer.write_episode(episode)

    run(tmp_path, jobs, mixed)
    summary = summarize(tmp_path / "trace.jsonl")
    assert summary["A1-0"]["solved_rate"] == 0.0 and summary["A1-1"]["solved_rate"] == 1.0
