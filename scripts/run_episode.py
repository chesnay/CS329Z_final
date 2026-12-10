"""Run one A1 episode end to end, for checks and debugging (build plan W1).

Batch runs belong to the runner (W9). This command runs a single episode with
the models in configs/models.json and writes a trace under outputs/episodes/.

    uv run --no-sync python scripts/run_episode.py --condition A1-1 \\
        --starters outputs/starter_check/RUN/starters_train.jsonl --problem 672/A --rank 3
"""

import argparse
import asyncio
import importlib.util
import json
import os
import sys
import time

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.agents.gatekeeper import Gatekeeper  # noqa: E402
from tagent.agents.teacher import Teacher  # noqa: E402
from tagent.data.clean_codeforces import load_problem  # noqa: E402
from tagent.episode.loop import TEACHER_CONDITIONS, EpisodeConfig, HarborTrialRunner, Starter, run_episode  # noqa: E402
from tagent.episode.trace import TraceWriter, code_fingerprint  # noqa: E402
from tagent.models.client import ModelClient, ModelSettings  # noqa: E402

EXPORTER = os.path.join(PROJECT_ROOT, "data", "example_code", "export_harbor_task.py")
# Hardened container (W6); includes network_mode: none.
OVERLAY = os.path.join(PROJECT_ROOT, "configs", "harbor-hardening.yaml")


def settings(entry):
    return ModelSettings(
        model_id=entry["model_id"],
        provider=entry.get("provider"),
        quantizations=tuple(entry["quantizations"]) if entry.get("quantizations") else None,
        temperature=entry.get("temperature"),
        reasoning_effort=entry.get("reasoning_effort"),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--condition", required=True, choices=["A1-0", "A1-1"])
    parser.add_argument("--starters", required=True)
    parser.add_argument("--problem", required=True)
    parser.add_argument("--rank", type=int, default=1)
    parser.add_argument("--round-limit", type=int, default=5)
    # No defaults for the teacher and Gatekeeper: they are chosen explicitly (D5 pilot, labelled set).
    parser.add_argument("--teacher")
    parser.add_argument("--gatekeeper")
    parser.add_argument("--student", default="student_ministral")
    args = parser.parse_args()
    if args.condition != "A1-0" and not (args.teacher and args.gatekeeper):
        raise SystemExit("A1-1 needs --teacher and --gatekeeper, chosen explicitly")

    with open(args.starters, encoding="utf-8") as handle:
        rows = [json.loads(line) for line in handle if line.strip()]
    row = next(r for r in rows if r["problem_id"] == args.problem and r["rank"] == args.rank)
    models = json.load(open(os.path.join(PROJECT_ROOT, "configs", "models.json"), encoding="utf-8"))["models"]
    student = models[args.student]
    run_id = time.strftime("%Y%m%d-%H%M%S") + "-" + args.condition
    run_dir = os.path.join(PROJECT_ROOT, "outputs", "episodes", run_id)
    config = EpisodeConfig(
        run_id=run_id,
        condition=args.condition,
        student_model=student["model_id"],
        student_temperature=student["temperature"],
        student_provider=student.get("provider"),
        student_quantizations=tuple(student["quantizations"]) if student.get("quantizations") else None,
        round_limit=args.round_limit,
    )
    writer = TraceWriter(run_dir)
    writer.write_manifest({"run_id": run_id, "code": code_fingerprint(PROJECT_ROOT), "condition": args.condition, "config": config.__dict__,
                           "models": {k: models[k] for k in (args.student, args.teacher, args.gatekeeper) if k},
                           "starter": {k: row[k] for k in ("problem_id", "submission_id", "rank")}})
    spec = importlib.util.spec_from_file_location("export_harbor_task", EXPORTER)
    exporter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(exporter)
    teacher = gatekeeper = None
    if args.condition in TEACHER_CONDITIONS:
        teacher = Teacher(ModelClient(settings(models[args.teacher]), os.path.join(run_dir, "calls", "teacher")))
        gatekeeper = Gatekeeper(ModelClient(settings(models[args.gatekeeper]), os.path.join(run_dir, "calls", "gatekeeper")))
    runner = HarborTrialRunner(os.path.join(run_dir, "jobs"), config, OVERLAY)
    episode = asyncio.run(
        run_episode(config, load_problem(args.problem), Starter.from_row(row), 1, writer=writer, runner=runner,
                    exporter=exporter, work_dir=os.path.join(run_dir, "tasks"), teacher=teacher,
                    gatekeeper=gatekeeper, code_version=code_fingerprint(PROJECT_ROOT), leak_check=exporter.hidden_output_leaks)
    )
    print(json.dumps({k: episode[k] for k in ("episode_id", "rounds_run", "solved", "solved_round", "totals")}, indent=2))
    print(f"trace: {os.path.relpath(run_dir, PROJECT_ROOT)}/trace.jsonl")


if __name__ == "__main__":
    main()
