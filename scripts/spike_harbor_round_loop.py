"""Spike for D1 option (d): a Python loop that runs one Harbor trial per round.

This is a throwaway feasibility test, not an experimental condition. It checks
the mechanics of sequential rounds through Harbor: carrying the student's
program forward, re-exporting the task each round, blocking the network, and
timing each round.

Every round uses the fixed teacher line "try again" (condition A run
sequentially). No teacher or gatekeeper model is called. The verifier output
is recorded for researcher inspection and is never shown to the student.

Known limitation kept on purpose: from round 2 the instruction still says
"Codeforces judged submission X as VERDICT", which describes the dataset
starter, not the previous round. Changing that text is an experimental
decision.

Example:
    uv run python scripts/spike_harbor_round_loop.py --env-file PATH
"""

import argparse
import glob
import importlib.util
import json
import os
import subprocess
import time

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPORT_PATH = os.path.join(PROJECT_ROOT, "data", "example_code", "export_harbor_task.py")
DEFAULT_OUT = os.path.join(PROJECT_ROOT, "outputs", "spike_d", "loop")
# Harbor's network_mode = "no-network" did not block traffic on macOS in the
# probe runs. This overlay sets Docker's network_mode: none on the task container.
NO_NETWORK_OVERLAY = os.path.join(PROJECT_ROOT, "outputs", "spike_d", "compose-no-network.yaml")


def load_exporter():
    spec = importlib.util.spec_from_file_location("export_harbor_task", EXPORT_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_overlay():
    os.makedirs(os.path.dirname(NO_NETWORK_OVERLAY), exist_ok=True)
    with open(NO_NETWORK_OVERLAY, "w", encoding="utf-8") as handle:
        handle.write("services:\n  main:\n    network_mode: none\n")


def export_round(exporter, problem_id, submission_id, round_dir, program):
    """Export the task, then replace the starter with the current program."""
    name = exporter.task_dir_name(problem_id, submission_id)
    split = exporter.submission_split(problem_id)
    task_dir = os.path.join(round_dir, split, name)
    exporter.export_harbor_task(problem_id, submission_id, task_dir, feedback="", allow_test=False)
    if program is not None:
        with open(os.path.join(task_dir, "environment", "solution.py"), "w", encoding="utf-8") as handle:
            handle.write(program)
    return task_dir


def run_trial(task_dir, jobs_dir, job, model, temperature, provider, env_file):
    command = [
        "uv", "run", "--no-sync", "harbor", "run",
        "--path", task_dir,
        "--agent", "tagent.agents.rewrite_student:RewriteStudent",
        "--model", model,
        "--agent-kwarg", f"temperature={temperature}",
        "--env-file", env_file,
        "--extra-docker-compose", NO_NETWORK_OVERLAY,
        "--n-attempts", "1",
        "--n-concurrent", "1",
        "--job-name", job,
        "--jobs-dir", jobs_dir,
        "--quiet",
    ]
    if provider:
        command[command.index("--env-file"):command.index("--env-file")] = ["--agent-kwarg", f"provider={provider}"]
    env = os.environ.copy()
    env["PYTHONPATH"] = os.path.join(PROJECT_ROOT, "src")
    started = time.monotonic()
    completed = subprocess.run(command, cwd=PROJECT_ROOT, env=env, capture_output=True, text=True)
    elapsed = time.monotonic() - started
    if completed.returncode != 0:
        raise SystemExit(f"harbor failed for {job}:\n{completed.stdout[-2000:]}\n{completed.stderr[-2000:]}")
    trials = [path for path in glob.glob(os.path.join(jobs_dir, job, "*")) if os.path.isdir(path)]
    if len(trials) != 1:
        raise SystemExit(f"expected one trial directory in {job}, found {len(trials)}")
    return trials[0], elapsed


def read_text(path):
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def phase_seconds(result, key):
    phase = result.get(key) or {}
    start, end = phase.get("started_at"), phase.get("finished_at")
    if not start or not end:
        return None
    from datetime import datetime

    return round((datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds(), 2)


def round_record(round_number, task_dir, trial_dir, elapsed):
    with open(os.path.join(trial_dir, "result.json"), encoding="utf-8") as handle:
        result = json.load(handle)
    verifier = result.get("verifier_result") or {}
    reward = verifier.get("reward", (verifier.get("rewards") or {}).get("reward"))
    agent = result.get("agent_result") or {}
    program = read_text(os.path.join(trial_dir, "agent", "rewritten_solution.py"))
    return {
        "round": round_number,
        "task_dir": os.path.relpath(task_dir, PROJECT_ROOT),
        "trial_dir": os.path.relpath(trial_dir, PROJECT_ROOT),
        "reward": reward,
        "exception": (result.get("exception_info") or {}).get("exception_type"),
        "program_returned": program is not None,
        "verifier_output": read_text(os.path.join(trial_dir, "verifier", "test-stdout.txt")),
        "tokens_in": agent.get("n_input_tokens"),
        "tokens_out": agent.get("n_output_tokens"),
        "cost_usd": agent.get("cost_usd"),
        "seconds_wall": round(elapsed, 2),
        "seconds_environment_setup": phase_seconds(result, "environment_setup"),
        "seconds_agent": phase_seconds(result, "agent_execution"),
        "seconds_verifier": phase_seconds(result, "verifier"),
    }, program


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--problem", default="34/C")
    parser.add_argument("--submission", default="226304866")
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--model", default="openrouter/mistralai/ministral-3b-2512")
    parser.add_argument("--temperature", type=float, default=0.7)
    parser.add_argument("--provider", default=None, help="optional OpenRouter host slug to pin; default lets OpenRouter choose")
    parser.add_argument("--env-file", required=True)
    parser.add_argument("--out", default=DEFAULT_OUT)
    args = parser.parse_args()

    if os.path.exists(args.out) and os.listdir(args.out):
        raise SystemExit(f"{args.out} is not empty. Choose another --out.")
    write_overlay()
    exporter = load_exporter()
    jobs_dir = os.path.join(args.out, "jobs")
    records = []
    program = None
    for round_number in range(1, args.rounds + 1):
        round_dir = os.path.join(args.out, f"round_{round_number:02d}")
        task_dir = export_round(exporter, args.problem, args.submission, round_dir, program)
        job = f"round_{round_number:02d}"
        print(f"round {round_number}: running", flush=True)
        trial_dir, elapsed = run_trial(task_dir, jobs_dir, job, args.model, args.temperature, args.provider, args.env_file)
        record, returned = round_record(round_number, task_dir, trial_dir, elapsed)
        records.append(record)
        print(
            f"round {round_number}: reward {record['reward']}, {record['seconds_wall']} s, "
            f"verifier: {(record['verifier_output'] or '').strip().splitlines()[:1]}",
            flush=True,
        )
        if record["reward"] in (1, 1.0):
            break
        # A round with no extracted program leaves the previous program in place.
        if returned is not None:
            program = returned

    summary = {
        "problem": args.problem,
        "submission": args.submission,
        "model": args.model,
        "temperature": args.temperature,
        "rounds_allowed": args.rounds,
        "rounds_run": len(records),
        "solved": any(record["reward"] in (1, 1.0) for record in records),
        "network_overlay": os.path.relpath(NO_NETWORK_OVERLAY, PROJECT_ROOT),
        "rounds": records,
    }
    with open(os.path.join(args.out, "summary.json"), "w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    print(f"summary: {os.path.relpath(os.path.join(args.out, 'summary.json'), PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
