"""Run the one-shot cond01 pilot on three problems and three small models.

Condition 01 is the default teacher line "try again". Each problem is one
Harbor job per model: rewrite-student asks for the whole program once, at
temperature 0, then the hidden tests grade it. Condition 02 is not run.

The three problems are data/splits/codeforces/repair_pilot_cond01.jsonl, one
row of each starter role from repair200.jsonl.

Examples:
    uv run python scripts/run_cond01_pilot.py --dry-run
    uv run python scripts/run_cond01_pilot.py
"""

import argparse
import json
import os
import subprocess
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PILOT_PATH = os.path.join(PROJECT_ROOT, "data", "splits", "codeforces", "repair_pilot_cond01.jsonl")
EXPORT = os.path.join(PROJECT_ROOT, "data", "example_code", "export_harbor_task.py")
TASK_ROOT = os.path.join(PROJECT_ROOT, "data", "example_code", "harbor_tasks", "train")
JOBS_DIR = os.path.join(PROJECT_ROOT, "data", "example_code", "harbor_jobs")
SUMMARY_PATH = os.path.join(JOBS_DIR, "cond01_pilot_summary.json")
DEFAULT_ENV = ".env"

# Slugs match the naming table in the testing-strategy memo.
MODELS = (
    ("llama-3.2-1b", "openrouter/meta-llama/llama-3.2-1b-instruct"),
    ("ministral-3b", "openrouter/mistralai/ministral-3b-2512"),
    ("llama-3.2-3b", "openrouter/meta-llama/llama-3.2-3b-instruct"),
)


def task_dir_name(problem_id, submission_id):
    return f"{problem_id.replace('/', '_')}__{submission_id}"


def job_name(task, slug):
    return f"{task}__{slug}__cond01__run01__iter01"


def load_pilot():
    rows = []
    with open(PILOT_PATH, encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    if len(rows) != 3:
        raise SystemExit(f"{PILOT_PATH} should contain 3 problems, found {len(rows)}")
    return rows


def export_tasks():
    """Export each pilot row with the default teacher line, and check it locally."""
    paths = []
    for row in load_pilot():
        name = task_dir_name(row["problem_id"], row["submission_id"])
        out_dir = os.path.join(TASK_ROOT, name)
        command = [
            "uv", "run", "python", EXPORT,
            row["problem_id"],
            "--submission", row["submission_id"],
            "--out", out_dir,
            "--check",
        ]
        print(f"export {row['problem_id']} {row['submission_id']} -> {name}", flush=True)
        subprocess.run(command, cwd=PROJECT_ROOT, check=True)
        paths.append((row, name, out_dir))
    return paths


def run_harbor(task, out_dir, slug, model, env_file):
    name = job_name(task, slug)
    command = [
        "uv", "run", "harbor", "run",
        "--path", out_dir,
        "--agent", "tagent.agents.rewrite_student:RewriteStudent",
        "--model", model,
        "--env-file", env_file,
        "--yes",
        "--job-name", name,
        "--jobs-dir", JOBS_DIR,
    ]
    env = os.environ.copy()
    env["PYTHONPATH"] = os.path.join(PROJECT_ROOT, "src")
    print(f"harbor {name}", flush=True)
    completed = subprocess.run(command, cwd=PROJECT_ROOT, env=env)
    return name, completed.returncode


def read_result(name):
    path = os.path.join(JOBS_DIR, name, "result.json")
    if not os.path.isfile(path):
        return {"job_name": name, "reward": None, "error": "no result.json"}
    with open(path, encoding="utf-8") as handle:
        result = json.load(handle)
    stats = result.get("stats") or {}
    reward = None
    n_errors = None
    exceptions = None
    for info in (stats.get("evals") or {}).values():
        metrics = info.get("metrics") or []
        if metrics and "mean" in metrics[0]:
            reward = metrics[0]["mean"]
        n_errors = info.get("n_errors")
        exceptions = info.get("exception_stats") or {}
        break
    return {
        "job_name": name,
        "reward": reward,
        "n_errors": n_errors,
        "exceptions": exceptions,
        "n_input_tokens": stats.get("n_input_tokens"),
        "n_output_tokens": stats.get("n_output_tokens"),
        "cost_usd": stats.get("cost_usd"),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--env-file", default=DEFAULT_ENV, help="env file that holds OPENROUTER_API_KEY")
    parser.add_argument("--dry-run", action="store_true", help="export and print the Harbor jobs, without calling a model")
    args = parser.parse_args()
    if not os.path.isfile(args.env_file):
        raise SystemExit(f"Env file not found: {args.env_file}")

    tasks = export_tasks()
    planned = []
    for _row, task, out_dir in tasks:
        for slug, model in MODELS:
            planned.append((task, out_dir, slug, model, job_name(task, slug)))
    if args.dry_run:
        for task, _out, slug, model, name in planned:
            print(f"would run {name} model {model}")
        print(f"DONE: dry-run, {len(planned)} jobs not started")
        return

    rows = []
    for task, out_dir, slug, model, name in planned:
        if os.path.isdir(os.path.join(JOBS_DIR, name)):
            raise SystemExit(f"Job directory already exists: {name}")
        _name, code = run_harbor(task, out_dir, slug, model, args.env_file)
        result = read_result(name)
        result["model_slug"] = slug
        result["model"] = model
        result["task"] = task
        result["exit_code"] = code
        rows.append(result)
        print(
            f"result {name} reward {result['reward']} exit {code} cost {result.get('cost_usd')}",
            flush=True,
        )

    os.makedirs(JOBS_DIR, exist_ok=True)
    summary = {"condition": "cond01", "attempts": 1, "temperature": 0, "jobs": rows}
    with open(SUMMARY_PATH, "w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)
        handle.write("\n")
    failed = [row for row in rows if row["exit_code"] != 0 or row["reward"] is None]
    print(f"Wrote {os.path.relpath(SUMMARY_PATH, PROJECT_ROOT)}")
    if failed:
        print(f"FAILED: {len(failed)} of {len(rows)} jobs had no reward")
        raise SystemExit(1)
    print(f"DONE: cond01 pilot, {len(rows)} jobs")


if __name__ == "__main__":
    main()
