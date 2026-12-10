"""Build, review, and freeze the teacher's memory (build plan W8; critical-path step 5).

Three steps, run in order:

1. ``draft``: records from a Train A1-1 run and lessons distilled by the frozen
   teacher, written to outputs/memory_drafts/NAME/ for review. Every lesson
   starts as pending_review.
2. Review: a researcher edits lessons.jsonl in the draft, setting each
   "status" to "approved" or "rejected" (and "review_note" if useful).
3. ``freeze``: writes the read-only, hashed snapshot to data/memory/NAME/.
   Only approved lessons are used by retrieval; all are kept for the record.

    uv run --no-sync python scripts/build_memory.py draft --run outputs/runs/TRAIN_RUN --teacher teacher_flash --name v1
    uv run --no-sync python scripts/build_memory.py freeze --name v1
"""

import argparse
import asyncio
import json
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.data.clean_codeforces import load_problem, problem_ids  # noqa: E402
from tagent.episode.trace import read_trace  # noqa: E402
from tagent.memory.lessons import Lesson, distill  # noqa: E402
from tagent.memory.records import Record, build_records  # noqa: E402
from tagent.memory.retrieval import K, MAX_LESSONS, PLACEBO_EXCLUDE  # noqa: E402
from tagent.memory.snapshot import write_snapshot  # noqa: E402
from tagent.models.client import ModelClient, ModelSettings  # noqa: E402

DRAFTS = os.path.join(PROJECT_ROOT, "outputs", "memory_drafts")
SNAPSHOTS = os.path.join(PROJECT_ROOT, "data", "memory")


def draft(args):
    out = os.path.join(DRAFTS, args.name)
    if os.path.exists(out):
        raise SystemExit(f"{out} exists")
    trace = read_trace(os.path.join(args.run, "trace.jsonl"))
    if any(r.get("split") != "train" for r in trace):
        raise SystemExit("memory is built from Train episodes only")
    problems = {pid: load_problem(pid) for pid in problem_ids("train")}
    records = build_records(trace, problems)
    entry = json.load(open(os.path.join(PROJECT_ROOT, "configs", "models.json"), encoding="utf-8"))["models"][args.teacher]
    client = ModelClient(
        ModelSettings(model_id=entry["model_id"], temperature=entry.get("temperature"),
                      reasoning_effort=entry.get("reasoning_effort")),
        os.path.join(out, "calls"),
    )
    lessons, report = asyncio.run(distill(client, records))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "records.jsonl"), "w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record.as_dict(), ensure_ascii=False) + "\n")
    with open(os.path.join(out, "lessons.jsonl"), "w", encoding="utf-8") as handle:
        for lesson in lessons:
            handle.write(json.dumps(lesson.as_dict(), ensure_ascii=False) + "\n")
    with open(os.path.join(out, "report.json"), "w", encoding="utf-8") as handle:
        json.dump({"source_run": os.path.relpath(args.run, PROJECT_ROOT), "teacher": args.teacher,
                   "records": len(records), "pool_a": sum(r.outcome == "passed" for r in records),
                   "lessons": len(lessons), "groups": report}, handle, indent=2, default=str)
    print(f"{len(records)} records ({sum(r.outcome == 'passed' for r in records)} passed), "
          f"{len(lessons)} lessons pending review in {os.path.relpath(out, PROJECT_ROOT)}/lessons.jsonl")


def freeze(args):
    source = os.path.join(DRAFTS, args.name)
    records = [Record.from_dict(json.loads(l)) for l in open(os.path.join(source, "records.jsonl"), encoding="utf-8") if l.strip()]
    lessons = [Lesson.from_dict(json.loads(l)) for l in open(os.path.join(source, "lessons.jsonl"), encoding="utf-8") if l.strip()]
    pending = [l.lesson_id for l in lessons if l.status == "pending_review"]
    if pending:
        raise SystemExit(f"{len(pending)} lessons not reviewed yet, for example {pending[:3]}")
    report = json.load(open(os.path.join(source, "report.json"), encoding="utf-8"))
    value = write_snapshot(os.path.join(SNAPSHOTS, args.name), records, lessons,
                           {"draft": os.path.relpath(source, PROJECT_ROOT), "source_run": report["source_run"],
                            "teacher": report["teacher"],
                            "retrieval": {"k": K, "max_lessons": MAX_LESSONS, "placebo_exclude": PLACEBO_EXCLUDE}})
    print(f"snapshot data/memory/{args.name} frozen; content_sha256 {value}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="step", required=True)
    one = sub.add_parser("draft")
    one.add_argument("--run", required=True)
    one.add_argument("--teacher", required=True)
    one.add_argument("--name", required=True)
    two = sub.add_parser("freeze")
    two.add_argument("--name", required=True)
    args = parser.parse_args()
    draft(args) if args.step == "draft" else freeze(args)


if __name__ == "__main__":
    main()
