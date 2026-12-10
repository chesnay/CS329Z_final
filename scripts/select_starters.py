"""Draw the A1 starters per problem and check each one twice in the verifier.

Implements handover D7.2 and D7.3 (build plan W5); the rule itself is in
``tagent.data.starters``. Every candidate is exported as a Harbor task and run
with Harbor's no-model ``nop`` agent, two attempts each, with the network
blocked (the D1 Compose override), so the verifier and container are the ones
the experiment uses. No model is called.

A starter is kept when both runs fail with the same failure kind. Rejected
candidates are replaced by the next one in the problem's random order, round
after round, until every problem has its quota or runs out of candidates.
Junk (notebooks, filler) is never eligible. Each kept starter is then labelled
once by a model as a genuine attempt, a different problem, or not an attempt;
the label is stored for a sensitivity analysis and never used for selection.

Examples:
    # three Train problems, written under outputs/ only
    uv run --no-sync python scripts/select_starters.py --split train --problems 672/A 630/K 34/A --check
    # the full selection for one split
    uv run --no-sync python scripts/select_starters.py --split train

Results: data/splits/codeforces/starters_<split>.jsonl and a manifest (full
runs), or outputs/starter_check/ (with --check). Each kept starter stores the
structured verifier result of its first run, which is round 1's evidence (P6).
"""

import argparse
import asyncio
import glob
import importlib.util
import json
import os
import subprocess
import sys
import time
from collections import Counter

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.data.clean_codeforces import load_problem, load_submissions, problem_ids  # noqa: E402
from tagent.data.starters import (  # noqa: E402
    ATTEMPT_PROMPT,
    ATTEMPT_SCHEMA,
    ATTEMPT_SYSTEM,
    ELIGIBLE_VERDICTS,
    attempt_prompt,
    attempt_verdict,
    junk_reason,
    MIN_LINES,
    NEAR_DUPLICATE,
    candidate_order,
    next_candidates,
    nonempty_lines,
    qualifies,
    seen_submission_ids,
    task_name,
)
from tagent.models.client import ModelClient, ModelSettings  # noqa: E402

EXPORTER = os.path.join(PROJECT_ROOT, "data", "example_code", "export_harbor_task.py")
SEEN_TEST_JOBS = os.path.join(PROJECT_ROOT, "data", "example_code", "harbor_jobs", "heldout_test__*")
OVERLAY = os.path.join(PROJECT_ROOT, "outputs", "spike_d", "compose-no-network.yaml")
DATA_OUT = os.path.join(PROJECT_ROOT, "data", "splits", "codeforces")
DEFAULT_SEED = 20261130
QUOTA = {"train": 5, "dev": 2, "test": 5}
MAX_ROUNDS = 25
LABEL_SETTINGS = ModelSettings(
    model_id="openrouter/openai/gpt-oss-120b",
    quantizations=("bf16", "fp16", "fp8"),
    temperature=0.0,
    reasoning_effort="low",
)


def load_exporter():
    spec = importlib.util.spec_from_file_location("export_harbor_task", EXPORTER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_overlay():
    os.makedirs(os.path.dirname(OVERLAY), exist_ok=True)
    with open(OVERLAY, "w", encoding="utf-8") as handle:
        handle.write("services:\n  main:\n    network_mode: none\n")


def seen_test_ids():
    names = []
    for job in glob.glob(SEEN_TEST_JOBS):
        names += [name for name in os.listdir(job) if os.path.isdir(os.path.join(job, name))]
    return seen_submission_ids(names)


def run_harbor(task_root, jobs_dir, job, concurrent):
    command = [
        "uv", "run", "--no-sync", "harbor", "run",
        "--path", task_root,
        "--agent", "nop",
        "--extra-docker-compose", OVERLAY,
        "--n-attempts", "2",
        "--n-concurrent", str(concurrent),
        "--job-name", job,
        "--jobs-dir", jobs_dir,
        "--yes",
        "--quiet",
    ]
    env = os.environ.copy()
    env["PYTHONPATH"] = os.path.join(PROJECT_ROOT, "src")
    started = time.monotonic()
    completed = subprocess.run(command, cwd=PROJECT_ROOT, env=env, capture_output=True, text=True)
    if completed.returncode != 0:
        raise SystemExit(f"harbor failed for {job}:\n{completed.stdout[-2000:]}\n{completed.stderr[-2000:]}")
    return round(time.monotonic() - started, 1)


def collect(jobs_dir, job):
    """Map task name -> list of structured verifier results (None if missing)."""
    runs = {}
    for trial in sorted(glob.glob(os.path.join(jobs_dir, job, "*", ""))):
        name = os.path.basename(os.path.dirname(trial)).rsplit("__", 1)[0]
        path = os.path.join(trial, "verifier", "result.json")
        result = None
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as handle:
                result = json.load(handle)
        runs.setdefault(name, []).append(result)
    return runs


def label_starters(rows, work):
    """Label each kept starter once (genuine / different problem / not an attempt).

    The label is stored for the sensitivity analysis and never used for
    selection. A failed call is stored as "error", never retried silently.
    """
    client = ModelClient(LABEL_SETTINGS, os.path.join(work, "attempt_labels"))
    semaphore = asyncio.Semaphore(16)

    async def one(row):
        async with semaphore:
            try:
                reply = await client.complete(
                    attempt_prompt(load_problem(row["problem_id"]), row["source"]),
                    call_name=f"{row['problem_id'].replace('/', '_')}_{row['submission_id']}",
                    system=ATTEMPT_SYSTEM,
                    response_format=ATTEMPT_SCHEMA,
                )
                verdict, reason = attempt_verdict(reply.text)
                served, cost = reply.provider_served, reply.cost_usd
            except Exception as error:  # noqa: BLE001 - recorded, not hidden
                verdict, reason, served, cost = "error", f"{type(error).__name__}: {error}"[:300], None, 0.0
            row["attempt_label"] = {
                "verdict": verdict,
                "reason": reason,
                "model": LABEL_SETTINGS.model_id,
                "provider_served": served,
                "cost_usd": cost,
            }

    async def run_all():
        await asyncio.gather(*(one(row) for row in rows))

    asyncio.run(run_all())


def select(split, problems, quota, seed, work, concurrent, exporter):
    excluded = seen_test_ids() if split == "test" else frozenset()
    orders, position, kept, pending_sources = {}, {}, {}, {}
    rejected, duplicates, empty = Counter(), Counter(), []
    junk = Counter()
    for problem_id in problems:
        submissions = load_submissions(problem_id)
        for submission in submissions:
            reason = junk_reason(submission.get("source") or "")
            if reason and submission.get("verdict") in ELIGIBLE_VERDICTS:
                junk[reason] += 1
        order = candidate_order(problem_id, submissions, seed, excluded)
        if not order:
            empty.append(problem_id)
        orders[problem_id], position[problem_id], kept[problem_id] = order, 0, []
    jobs, seconds = [], 0.0
    for round_number in range(1, MAX_ROUNDS + 1):
        batch = {}
        for problem_id in problems:
            need = quota - len(kept[problem_id])
            if need <= 0:
                continue
            held = [row["source"] for row in kept[problem_id]]
            taken, position[problem_id], skipped = next_candidates(
                orders[problem_id], position[problem_id], need, held
            )
            duplicates[problem_id] += skipped
            for row in taken:
                batch[task_name(problem_id, str(row["submission_id"]))] = (problem_id, row)
        if not batch:
            break
        task_root = os.path.join(work, split, f"round_{round_number:02d}", split)
        for name, (problem_id, row) in batch.items():
            exporter.export_harbor_task(
                problem_id, str(row["submission_id"]), os.path.join(task_root, name), allow_test=(split == "test")
            )
        job = f"starters_{split}_r{round_number:02d}"
        print(f"{split} round {round_number}: {len(batch)} candidates", flush=True)
        seconds += run_harbor(task_root, os.path.join(work, "jobs"), job, concurrent)
        jobs.append(job)
        runs = collect(os.path.join(work, "jobs"), job)
        for name, (problem_id, row) in batch.items():
            results = runs.get(name, [])
            ok, reason = qualifies(results)
            if not ok:
                rejected[reason] += 1
                continue
            kept[problem_id].append(
                {
                    "split": split,
                    "problem_id": problem_id,
                    "submission_id": str(row["submission_id"]),
                    "codeforces_verdict": row["verdict"],
                    "nonempty_lines": nonempty_lines(row["source"]),
                    "failure_kind": reason,
                    "round1_result": results[0],
                    "check_results": results,
                    "source": row["source"],
                }
            )
    rows = []
    for problem_id in problems:
        for rank, row in enumerate(kept[problem_id], start=1):
            rows.append({"rank": rank, **row})
    label_starters(rows, work)
    short = {pid: len(kept[pid]) for pid in problems if len(kept[pid]) < quota}
    manifest = {
        "split": split,
        "seed": seed,
        "quota": quota,
        "rule": {
            "eligible_verdicts": sorted(ELIGIBLE_VERDICTS),
            "min_nonempty_lines": MIN_LINES,
            "near_duplicate_similarity": NEAR_DUPLICATE,
            "checks": "two Harbor runs (nop agent, network none); kept if both fail with the same kind",
            "excluded_seen_test_starters": len(excluded),
            "junk_rules": "notebook pasted as code; filler (one code line is more than half the code)",
            "attempt_label": {"model": LABEL_SETTINGS.model_id, "temperature": 0.0, "prompt": ATTEMPT_PROMPT},
        },
        "junk_submissions_excluded": dict(junk),
        "attempt_labels": dict(Counter(row["attempt_label"]["verdict"] for row in rows)),
        "attempt_label_cost_usd": round(sum(row["attempt_label"]["cost_usd"] for row in rows), 4),
        "problems": len(problems),
        "starters_kept": len(rows),
        "problems_short": short,
        "problems_without_candidates": empty,
        "rejected": dict(rejected),
        "near_duplicates_skipped": sum(duplicates.values()),
        "failure_kinds": dict(Counter(row["failure_kind"] for row in rows)),
        "harbor_jobs": jobs,
        "harbor_seconds": round(seconds, 1),
    }
    return rows, manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--split", required=True, choices=sorted(QUOTA))
    parser.add_argument("--problems", nargs="*", help="limit to these problem IDs")
    parser.add_argument("--quota", type=int, help="starters per problem (default: D7.3)")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--concurrent", type=int, default=4)
    parser.add_argument("--check", action="store_true", help="write under outputs/starter_check only")
    args = parser.parse_args()

    problems = args.problems or problem_ids(args.split)
    unknown = [pid for pid in problems if pid not in set(problem_ids(args.split))]
    if unknown:
        raise SystemExit(f"not clean {args.split} problems: {unknown}")
    quota = args.quota or QUOTA[args.split]
    base = os.path.join(PROJECT_ROOT, "outputs", "starter_check" if args.check else "starter_selection")
    work = os.path.join(base, time.strftime("%Y%m%d-%H%M%S"))
    write_overlay()
    rows, manifest = select(args.split, problems, quota, args.seed, work, args.concurrent, load_exporter())
    manifest["work_dir"] = os.path.relpath(work, PROJECT_ROOT)
    out = work if args.check else DATA_OUT
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, f"starters_{args.split}.jsonl"), "w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    with open(os.path.join(out, f"starters_{args.split}_manifest.json"), "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2)
        handle.write("\n")
    print(json.dumps({key: manifest[key] for key in ("starters_kept", "problems_short", "rejected", "failure_kinds", "attempt_labels", "harbor_seconds")}))
    print(f"written to {os.path.relpath(out, PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
