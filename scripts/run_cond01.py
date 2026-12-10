"""Run condition 01 five times on each of the 200 repair problems.

Condition 01 is the default teacher line "try again". The problems are
data/splits/codeforces/repair200.jsonl. Each task is exported once into
data/example_code/harbor_tasks/cond01/train/. Each of the three OpenRouter
models is one Harbor job with five attempts per problem, four trials at a
time. Temperature is 0.7 on every attempt, the same value for every model.
A job that stops early resumes when this command is run again with the same
arguments.

Examples:
    uv run python scripts/run_cond01.py --export-only
    uv run python scripts/run_cond01.py
"""

import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST_PATH = os.path.join(PROJECT_ROOT, "data", "splits", "codeforces", "repair200.jsonl")
EXPORT_PATH = os.path.join(PROJECT_ROOT, "data", "example_code", "export_harbor_task.py")
# The exporter requires the task's parent directory to be named for the split.
TASK_ROOT = os.path.join(PROJECT_ROOT, "data", "example_code", "harbor_tasks", "cond01", "train")
JOBS_DIR = os.path.join(PROJECT_ROOT, "data", "example_code", "harbor_jobs")
SUMMARY_PATH = os.path.join(JOBS_DIR, "cond01_summary.json")
DEFAULT_ENV = ".env"
N_CONCURRENT = 4
N_ATTEMPTS = 5
TEMPERATURE = 0.7

MODELS = (
    ("llama-3.2-1b", "openrouter/meta-llama/llama-3.2-1b-instruct"),
    ("ministral-3b", "openrouter/mistralai/ministral-3b-2512"),
    ("llama-3.2-3b", "openrouter/meta-llama/llama-3.2-3b-instruct"),
)


def task_dir_name(problem_id, submission_id):
    return f"{problem_id.replace('/', '_')}__{submission_id}"


def job_name(slug):
    token = str(TEMPERATURE).replace(".", "")
    return f"cond01__{slug}__k{N_ATTEMPTS}__t{token}"


def load_rows():
    rows = []
    with open(LIST_PATH, encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    if len(rows) != 200:
        raise SystemExit(f"{LIST_PATH} should contain 200 problems, found {len(rows)}")
    return rows


def load_exporter():
    spec = importlib.util.spec_from_file_location("export_harbor_task", EXPORT_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def already_exported(out_dir, submission_id):
    path = os.path.join(out_dir, "task.toml")
    if not os.path.isfile(path):
        return False
    with open(path, encoding="utf-8") as handle:
        return f'faulty_submission_id = "{submission_id}"' in handle.read()


def check_task(exporter, out_dir, problem_id):
    """Grade the hidden solution and the starter. Return (oracle_ok, starter_fails).

    The shortest accepted submission is not always correct on the stored official
    tests. The verifier grades the model against those tests, so an oracle miss
    does not remove the problem. A starter that already passes is not a repair.
    """
    tests_path = os.path.join(out_dir, "tests", "official_tests.json")
    oracle_ok = exporter.program_passes(os.path.join(out_dir, "solution", "solution.py"), tests_path)
    starter_ok = exporter.program_passes(os.path.join(out_dir, "environment", "solution.py"), tests_path)
    if not oracle_ok:
        print(f"note: shortest accepted program does not pass {problem_id}", flush=True)
    if starter_ok:
        print(f"FAILED: starter already passes {problem_id}", flush=True)
    return oracle_ok, not starter_ok


def export_all(force):
    exporter = load_exporter()
    exported = 0
    skipped = 0
    oracle_misses = []
    left_out = []
    for index, row in enumerate(load_rows(), start=1):
        name = task_dir_name(row["problem_id"], row["submission_id"])
        out_dir = os.path.join(TASK_ROOT, name)
        if not force and already_exported(out_dir, row["submission_id"]):
            skipped += 1
        else:
            print(f"export {index}/200 {row['problem_id']}", flush=True)
            try:
                exporter.export_harbor_task(
                    row["problem_id"], row["submission_id"], out_dir, feedback="", allow_test=False
                )
            except SystemExit as exc:
                message = exc.code if isinstance(exc.code, str) else "export refused"
                print(f"note: skipped {row['problem_id']}: {message}", flush=True)
                left_out.append(row["problem_id"])
                continue
            oracle_ok, starter_fails = check_task(exporter, out_dir, row["problem_id"])
            if not oracle_ok:
                oracle_misses.append(row["problem_id"])
            if not starter_fails:
                print(f"note: skipped {row['problem_id']}: starter already passes", flush=True)
                left_out.append(row["problem_id"])
                if os.path.isdir(out_dir):
                    shutil.rmtree(out_dir)
                continue
            exported += 1
        if index % 25 == 0:
            print(
                f"PROGRESS: exported {index}/200 ({exported} written, {skipped} already present, "
                f"{len(oracle_misses)} accepted programs miss the stored tests)",
                flush=True,
            )
    print(
        f"PROGRESS: export done, {exported} written, {skipped} already present, "
        f"{len(oracle_misses)} accepted programs miss the stored tests, {len(left_out)} left out",
        flush=True,
    )
    if left_out:
        print("left out: " + ", ".join(left_out), flush=True)


def run_model(slug, model, env_file):
    name = job_name(slug)
    command = [
        "uv", "run", "harbor", "run",
        "--path", TASK_ROOT,
        "--agent", "tagent.agents.rewrite_student:RewriteStudent",
        "--model", model,
        "--env-file", env_file,
        "--yes",
        "--n-concurrent", str(N_CONCURRENT),
        "--n-attempts", str(N_ATTEMPTS),
        "--agent-kwarg", f"temperature={TEMPERATURE}",
        "--job-name", name,
        "--jobs-dir", JOBS_DIR,
    ]
    env = os.environ.copy()
    env["PYTHONPATH"] = os.path.join(PROJECT_ROOT, "src")
    print(f"PROGRESS: harbor {name}", flush=True)
    completed = subprocess.run(command, cwd=PROJECT_ROOT, env=env)
    print(f"PROGRESS: {name} exit {completed.returncode}", flush=True)
    return completed.returncode


def summarize():
    """One row per problem per model, from each trial's result.json."""
    by_task = {
        task_dir_name(row["problem_id"], row["submission_id"]): row
        for row in load_rows()
    }
    jobs = []
    for slug, model in MODELS:
        name = job_name(slug)
        job_dir = os.path.join(JOBS_DIR, name)
        trials = []
        if os.path.isdir(job_dir):
            for entry in sorted(os.listdir(job_dir)):
                result_path = os.path.join(job_dir, entry, "result.json")
                if not os.path.isfile(result_path):
                    continue
                with open(result_path, encoding="utf-8") as handle:
                    result = json.load(handle)
                task_name = (result.get("task_name") or "").split("/", 1)[-1]
                reward = (result.get("verifier_result") or {}).get("reward")
                if reward is None:
                    rewards = (result.get("verifier_result") or {}).get("rewards") or {}
                    reward = rewards.get("reward")
                trials.append({
                    "task": task_name,
                    "problem_id": by_task.get(task_name, {}).get("problem_id"),
                    "role": by_task.get(task_name, {}).get("role"),
                    "rating_band": by_task.get(task_name, {}).get("rating_band"),
                    "reward": reward,
                    "exception": (result.get("exception_info") or {}).get("exception_type"),
                })
        solved = sum(1 for trial in trials if trial["reward"] == 1 or trial["reward"] == 1.0)
        by_problem = {}
        for trial in trials:
            by_problem.setdefault(trial["task"], []).append(trial["reward"])
        solved_any = sum(
            1 for rewards in by_problem.values() if any(reward == 1 or reward == 1.0 for reward in rewards)
        )
        jobs.append({
            "job_name": name,
            "model_slug": slug,
            "model": model,
            "n_attempts": N_ATTEMPTS,
            "n_trials": len(trials),
            "n_problems": len(by_problem),
            "n_solved_trials": solved,
            "n_solved_any_attempt": solved_any,
            "trials": trials,
        })
    summary = {"condition": "cond01", "attempts": N_ATTEMPTS, "temperature": TEMPERATURE, "jobs": jobs}
    os.makedirs(JOBS_DIR, exist_ok=True)
    with open(SUMMARY_PATH, "w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)
        handle.write("\n")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--env-file", default=DEFAULT_ENV)
    parser.add_argument("--export-only", action="store_true", help="export and check the 200 tasks, then stop")
    parser.add_argument("--force-export", action="store_true", help="re-export tasks that are already present")
    args = parser.parse_args()
    if not os.path.isfile(args.env_file):
        raise SystemExit(f"Env file not found: {args.env_file}")

    export_all(force=args.force_export)
    if args.export_only:
        print("DONE: export only")
        return

    codes = []
    for slug, model in MODELS:
        codes.append(run_model(slug, model, args.env_file))
    summary = summarize()
    print(f"Wrote {os.path.relpath(SUMMARY_PATH, PROJECT_ROOT)}", flush=True)
    for job in summary["jobs"]:
        print(
            f"result {job['model_slug']} any-attempt {job['n_solved_any_attempt']} of {job['n_problems']}"
            f" problems, trials {job['n_solved_trials']} of {job['n_trials']}",
            flush=True,
        )
    n_problems = len([name for name in os.listdir(TASK_ROOT) if os.path.isdir(os.path.join(TASK_ROOT, name))])
    expected = n_problems * N_ATTEMPTS
    if any(code != 0 for code in codes) or any(job["n_trials"] != expected for job in summary["jobs"]):
        print(f"FAILED: a model job did not finish all {expected} trials ({n_problems} problems x {N_ATTEMPTS})", flush=True)
        raise SystemExit(1)
    print(f"DONE: cond01 on {n_problems} problems, {N_ATTEMPTS} attempts each", flush=True)


if __name__ == "__main__":
    main()
