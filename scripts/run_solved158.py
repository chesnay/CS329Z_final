"""Run the three small student models on the repair problems a strong coder solved.

The 158 problems are the repair200 rows whose stored statement a coding model
has already passed: the first instruction check, the 697/B formula repair, or
a later Qwen3-Coder solve. Each task is a condition-01 repair. The student
sees the statement and the failed submission, and the teacher line is
"try again". Harbor runs five attempts at temperature 0.7.

Tasks go to data/example_code/harbor_tasks/solved158/train. Job names start
with solved158, so this does not resume the stopped cond01 job.

Examples:
    uv run python scripts/run_solved158.py --export-only
    uv run python scripts/run_solved158.py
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
AUDIT_PATH = os.path.join(PROJECT_ROOT, "data", "example_code", "instruction_audit.jsonl")
FROM_SOLUTION_AUDIT = os.path.join(
    PROJECT_ROOT, "data", "example_code", "instruction_audit_from_solution.jsonl"
)
REVIEW_PATH = os.path.join(PROJECT_ROOT, "data", "example_code", "instruction_statement_review.jsonl")
EXPORT_PATH = os.path.join(PROJECT_ROOT, "data", "example_code", "export_harbor_task.py")
TASK_ROOT = os.path.join(PROJECT_ROOT, "data", "example_code", "harbor_tasks", "solved158", "train")
MANIFEST_PATH = os.path.join(PROJECT_ROOT, "data", "example_code", "harbor_tasks", "solved158", "manifest.json")
JOBS_DIR = os.path.join(PROJECT_ROOT, "data", "example_code", "harbor_jobs")
SUMMARY_PATH = os.path.join(JOBS_DIR, "solved158_summary.json")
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
    return f"solved158__{slug}__k{N_ATTEMPTS}__t{token}"


def _latest(path):
    latest = {}
    if not os.path.isfile(path):
        return latest
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                record = json.loads(line)
                latest[record["problem_id"]] = record
    return latest


def solved_ids():
    """Repair problems a strong coder has passed on the stored or repaired statement."""
    first = _latest(AUDIT_PATH)
    from_solution = _latest(FROM_SOLUTION_AUDIT)
    review = _latest(REVIEW_PATH)
    solved = set()
    for problem_id, record in first.items():
        if record.get("status") == "usable":
            solved.add(problem_id)
    for problem_id, record in from_solution.items():
        if record.get("status") == "amended":
            solved.add(problem_id)
    for problem_id, record in review.items():
        if record.get("smart_solve") == "usable":
            solved.add(problem_id)
    return solved


def load_rows():
    solved = solved_ids()
    rows = []
    with open(LIST_PATH, encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            row = json.loads(line)
            if row["problem_id"] in solved:
                rows.append(row)
    if len(rows) != 158:
        raise SystemExit(f"Expected 158 solved repair problems, found {len(rows)}")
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


def export_all(force):
    exporter = load_exporter()
    exported = 0
    skipped = 0
    left_out = []
    for index, row in enumerate(load_rows(), start=1):
        name = task_dir_name(row["problem_id"], row["submission_id"])
        out_dir = os.path.join(TASK_ROOT, name)
        if not force and already_exported(out_dir, row["submission_id"]):
            skipped += 1
            continue
        print(f"export {index}/158 {row['problem_id']}", flush=True)
        try:
            exporter.export_harbor_task(
                row["problem_id"], row["submission_id"], out_dir, feedback="", allow_test=False
            )
        except SystemExit as exc:
            message = exc.code if isinstance(exc.code, str) else "export refused"
            print(f"note: skipped {row['problem_id']}: {message}", flush=True)
            left_out.append({"problem_id": row["problem_id"], "reason": message})
            continue
        starter_ok = exporter.program_passes(
            os.path.join(out_dir, "environment", "solution.py"),
            os.path.join(out_dir, "tests", "official_tests.json"),
        )
        if starter_ok:
            print(f"note: skipped {row['problem_id']}: starter already passes", flush=True)
            left_out.append({"problem_id": row["problem_id"], "reason": "starter already passes"})
            shutil.rmtree(out_dir)
            continue
        exported += 1
    present = [
        name for name in os.listdir(TASK_ROOT)
        if os.path.isdir(os.path.join(TASK_ROOT, name))
    ] if os.path.isdir(TASK_ROOT) else []
    manifest = {
        "solved_problems": 158,
        "exported_this_run": exported,
        "already_present": skipped,
        "tasks": len(present),
        "left_out": left_out,
        "n_attempts": N_ATTEMPTS,
        "temperature": TEMPERATURE,
        "models": [{"slug": slug, "model": model} for slug, model in MODELS],
    }
    os.makedirs(os.path.dirname(MANIFEST_PATH), exist_ok=True)
    with open(MANIFEST_PATH, "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2)
        handle.write("\n")
    print(
        f"PROGRESS: export done, {exported} written, {skipped} already present, "
        f"{len(present)} tasks, {len(left_out)} left out",
        flush=True,
    )
    if left_out:
        print("left out: " + ", ".join(item["problem_id"] for item in left_out), flush=True)
    return manifest


def run_model(slug, model, env_file):
    name = job_name(slug)
    if name.startswith("cond01"):
        raise SystemExit(f"Refusing to resume the stopped cond01 job: {name}")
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
                row = by_task.get(task_name, {})
                trials.append({
                    "task": task_name,
                    "problem_id": row.get("problem_id"),
                    "role": row.get("role"),
                    "rating_band": row.get("rating_band"),
                    "reward": reward,
                    "exception": (result.get("exception_info") or {}).get("exception_type"),
                })
        solved = sum(1 for trial in trials if trial["reward"] == 1 or trial["reward"] == 1.0)
        by_problem = {}
        for trial in trials:
            by_problem.setdefault(trial["problem_id"], []).append(trial["reward"])
        solved_any = sum(
            1 for rewards in by_problem.values() if any(reward == 1 or reward == 1.0 for reward in rewards)
        )
        jobs.append({
            "job_name": name,
            "model_slug": slug,
            "model": model,
            "n_attempts": N_ATTEMPTS,
            "temperature": TEMPERATURE,
            "n_trials": len(trials),
            "n_problems": len(by_problem),
            "n_solved_trials": solved,
            "n_solved_any_attempt": solved_any,
            "trials": trials,
        })
    summary = {
        "condition": "cond01",
        "set": "solved158",
        "attempts": N_ATTEMPTS,
        "temperature": TEMPERATURE,
        "jobs": jobs,
    }
    os.makedirs(JOBS_DIR, exist_ok=True)
    with open(SUMMARY_PATH, "w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)
        handle.write("\n")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--env-file", default=DEFAULT_ENV)
    parser.add_argument("--export-only", action="store_true", help="export and check the tasks, then stop")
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
    n_problems = len([
        name for name in os.listdir(TASK_ROOT)
        if os.path.isdir(os.path.join(TASK_ROOT, name))
    ])
    expected = n_problems * N_ATTEMPTS
    if any(code != 0 for code in codes) or any(job["n_trials"] != expected for job in summary["jobs"]):
        print(
            f"FAILED: a model job did not finish all {expected} trials "
            f"({n_problems} problems x {N_ATTEMPTS})",
            flush=True,
        )
        raise SystemExit(1)
    print(f"DONE: solved158 on {n_problems} problems, {N_ATTEMPTS} attempts each", flush=True)


if __name__ == "__main__":
    main()
