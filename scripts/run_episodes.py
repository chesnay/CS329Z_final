"""Run A1 episodes in parallel, resumable (build plan W9).

Each run directory holds manifest.json (written once), trace.jsonl (finished
episodes only), failures.jsonl (infrastructure failures), and summary.json.
Running the same command again resumes: finished episodes are skipped. A
resume with different settings is refused.

    uv run --no-sync python scripts/run_episodes.py --run-dir outputs/runs/NAME \\
        --starters data/splits/codeforces/starters_dev.jsonl --conditions A1-0 A1-1 \\
        --ranks 2 --repetitions 1 --workers 8
"""

import argparse
import asyncio
import hashlib
import importlib.util
import json
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.agents.gatekeeper import Gatekeeper  # noqa: E402
from tagent.agents.teacher import Teacher  # noqa: E402
from tagent.data.clean_codeforces import load_problem  # noqa: E402
from tagent.episode.loop import (  # noqa: E402
    TEACHER_CONDITIONS,
    EpisodeConfig,
    HarborTrialRunner,
    InfrastructureError,
    Starter,
    run_episode,
)
from tagent.episode.runner import make_jobs, run_jobs, summarize  # noqa: E402
from tagent.episode.trace import TraceWriter, code_fingerprint  # noqa: E402
from tagent.memory.snapshot import MEMORY_CONDITIONS, MemoryProvider, load_snapshot  # noqa: E402
from tagent.models.client import ModelClient, ModelSettings  # noqa: E402

EXPORTER = os.path.join(PROJECT_ROOT, "data", "example_code", "export_harbor_task.py")
# Hardened container (W6); includes network_mode: none.
OVERLAY = os.path.join(PROJECT_ROOT, "configs", "harbor-hardening.yaml")
DEFAULT_SEED = 20261130


def settings(entry):
    return ModelSettings(
        model_id=entry["model_id"],
        provider=entry.get("provider"),
        quantizations=tuple(entry["quantizations"]) if entry.get("quantizations") else None,
        temperature=entry.get("temperature"),
        reasoning_effort=entry.get("reasoning_effort"),
    )


def sha256_file(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run-dir", required=True)
    parser.add_argument("--starters", required=True)
    parser.add_argument("--conditions", nargs="+", required=True, choices=["A1-0", "A1-1", "A1-R", "A1-L", "A1-2", "A1-P"])
    parser.add_argument("--snapshot", help="frozen memory snapshot directory; required for memory conditions")
    parser.add_argument("--pool", choices=["a", "b"], help="record pool for memory conditions (D6 part 1)")
    parser.add_argument("--ranks", type=int, required=True, help="first N starters per problem")
    parser.add_argument("--repetitions", type=int, default=1)
    parser.add_argument("--problems", nargs="*", help="limit to these problems")
    parser.add_argument("--round-limit", type=int, default=5)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--max-retries", type=int, default=2)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    # No defaults: the teacher (D5 pilot) and Gatekeeper (labelled set) are chosen
    # explicitly for every run that uses them.
    parser.add_argument("--teacher", help="configs/models.json key; required for teacher conditions")
    parser.add_argument("--gatekeeper", help="configs/models.json key; required for teacher conditions")
    parser.add_argument("--aggregation", default="majority", choices=["single", "majority", "unanimous"])
    parser.add_argument("--student", default="student_ministral")
    args = parser.parse_args()

    run_dir = os.path.abspath(args.run_dir)
    run_id = os.path.basename(run_dir.rstrip("/"))
    with open(args.starters, encoding="utf-8") as handle:
        starters = [json.loads(line) for line in handle if line.strip()]
    if args.problems:
        starters = [row for row in starters if row["problem_id"] in set(args.problems)]
    models = json.load(open(os.path.join(PROJECT_ROOT, "configs", "models.json"), encoding="utf-8"))["models"]
    student = models[args.student]
    uses_teacher = any(c in TEACHER_CONDITIONS for c in args.conditions)
    if uses_teacher and not (args.teacher and args.gatekeeper):
        raise SystemExit("teacher conditions need --teacher and --gatekeeper, chosen explicitly")
    uses_memory = any(c in MEMORY_CONDITIONS for c in args.conditions)
    if uses_memory and not (args.snapshot and args.pool):
        raise SystemExit("memory conditions need --snapshot and --pool")
    snapshot = load_snapshot(args.snapshot) if uses_memory else None
    settings_record = {
        "run_id": run_id,
        "starters_file": os.path.relpath(args.starters, PROJECT_ROOT),
        "starters_sha256": sha256_file(args.starters),
        "problems": args.problems,
        "conditions": args.conditions,
        "ranks": args.ranks,
        "repetitions": args.repetitions,
        "round_limit": args.round_limit,
        "seed": args.seed,
        "max_attempts": 3,
        "aggregation": args.aggregation if uses_teacher else None,
        "memory_snapshot": snapshot.content_sha256 if snapshot else None,
        "pool": args.pool if uses_memory else None,
        "models": {
            "student": student,
            "teacher": models[args.teacher] if uses_teacher else None,
            "gatekeeper": models[args.gatekeeper] if uses_teacher else None,
        },
    }
    manifest_path = os.path.join(run_dir, "manifest.json")
    writer = TraceWriter(run_dir)
    if os.path.exists(manifest_path):
        stored = json.load(open(manifest_path, encoding="utf-8"))
        changed = [key for key, value in settings_record.items() if stored.get("settings", {}).get(key) != value]
        if changed:
            raise SystemExit(f"refusing to resume {run_id}: settings differ in {changed}")
        print(f"resuming {run_id}")
    else:
        writer.write_manifest({"settings": settings_record, "code": code_fingerprint(PROJECT_ROOT)})

    spec = importlib.util.spec_from_file_location("export_harbor_task", EXPORTER)
    exporter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(exporter)
    teacher = gatekeeper = None
    if uses_teacher:
        teacher = Teacher(ModelClient(settings(models[args.teacher]), os.path.join(run_dir, "calls", "teacher")))
        gatekeeper = Gatekeeper(
            ModelClient(settings(models[args.gatekeeper]), os.path.join(run_dir, "calls", "gatekeeper")),
            aggregation=args.aggregation,
        )
    by_key = {(row["problem_id"], str(row["submission_id"])): row for row in starters}
    providers = {}
    if uses_memory:
        providers = {c: MemoryProvider(snapshot, c, args.pool) for c in args.conditions if c in MEMORY_CONDITIONS}
    fingerprint = code_fingerprint(PROJECT_ROOT)
    jobs = make_jobs(starters, args.conditions, args.ranks, args.repetitions, args.seed)

    async def episode_fn(job, buffer):
        config = EpisodeConfig(
            run_id=run_id, condition=job.condition, student_model=student["model_id"],
            student_temperature=student["temperature"], student_provider=student.get("provider"),
            student_quantizations=tuple(student["quantizations"]) if student.get("quantizations") else None,
            round_limit=args.round_limit,
        )
        runner = HarborTrialRunner(os.path.join(run_dir, "jobs"), config, OVERLAY)
        uses = job.condition in TEACHER_CONDITIONS
        return await run_episode(
            config, load_problem(job.problem_id), Starter.from_row(by_key[(job.problem_id, job.starter_id)]),
            job.repetition, writer=buffer, runner=runner, exporter=exporter,
            work_dir=os.path.join(run_dir, "tasks"), teacher=teacher if uses else None,
            gatekeeper=gatekeeper if uses else None, code_version=fingerprint,
            memory_provider=providers.get(job.condition),
            leak_check=exporter.hidden_output_leaks,
        )

    print(f"{len(jobs)} episodes in this run; {args.workers} workers", flush=True)
    counts = asyncio.run(run_jobs(
        jobs, run_id=run_id, writer=writer, run_dir=run_dir, episode_fn=episode_fn,
        workers=args.workers, max_retries=args.max_retries, infrastructure_errors=(InfrastructureError,),
    ))
    summary = {"counts": counts, "by_condition": summarize(os.path.join(run_dir, "trace.jsonl"))}
    with open(os.path.join(run_dir, "summary.json"), "w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)
        handle.write("\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
