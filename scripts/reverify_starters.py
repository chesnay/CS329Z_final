"""Re-run every selected starter once under the hardened setup (build plan W6).

Starter selection used the earlier, unhardened verifier. Episodes run hardened
(program as nobody, 1 CPU, limits), which can change outcomes, timeouts above
all. This script runs each starter once with the no-model nop agent, the
hardened verifier, the pinned image, and configs/harbor-hardening.yaml, then:

- stores the hardened result as ``round1_result`` (the evidence shown in round
  1), keeping the earlier one as ``round1_result_unhardened``;
- marks each starter ``agrees`` (same failure kind), ``kind_changed`` (still
  fails, differently; kept with the new evidence), ``passes_hardened`` (no
  longer fails; must be replaced before use), or ``error`` (no result).

The previous file is copied to outputs/superseded/ first.

    uv run --no-sync python scripts/reverify_starters.py --split dev
"""

import argparse
import glob
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time
from collections import Counter

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

EXPORTER = os.path.join(PROJECT_ROOT, "data", "example_code", "export_harbor_task.py")
OVERLAY = os.path.join(PROJECT_ROOT, "configs", "harbor-hardening.yaml")
DATA = os.path.join(PROJECT_ROOT, "data", "splits", "codeforces")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--split", required=True, choices=["train", "dev", "test"])
    parser.add_argument("--concurrent", type=int, default=8)
    parser.add_argument("--only-new", action="store_true", help="check only starters not yet re-verified (replacements)")
    args = parser.parse_args()

    path = os.path.join(DATA, f"starters_{args.split}.jsonl")
    with open(path, encoding="utf-8") as handle:
        rows = [json.loads(line) for line in handle if line.strip()]
    spec = importlib.util.spec_from_file_location("export_harbor_task", EXPORTER)
    exporter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(exporter)

    work = os.path.join(PROJECT_ROOT, "outputs", "starter_reverify", time.strftime("%Y%m%d-%H%M%S"))
    tasks = os.path.join(work, args.split)
    names = {}
    for row in rows:
        if args.only_new and row.get("reverify"):
            continue
        name = exporter.task_dir_name(row["problem_id"], row["submission_id"])
        names[name] = row
        exporter.export_harbor_task(
            row["problem_id"], str(row["submission_id"]), os.path.join(tasks, name),
            allow_test=(args.split == "test"), hardened=True,
        )
    command = [
        "uv", "run", "--no-sync", "harbor", "run", "--path", tasks, "--agent", "nop",
        "--extra-docker-compose", OVERLAY, "--n-attempts", "1", "--n-concurrent", str(args.concurrent),
        "--job-name", f"reverify_{args.split}", "--jobs-dir", os.path.join(work, "jobs"), "--yes", "--quiet",
    ]
    started = time.monotonic()
    completed = subprocess.run(command, cwd=PROJECT_ROOT, capture_output=True, text=True)
    if completed.returncode != 0:
        raise SystemExit(f"harbor failed:\n{completed.stderr[-2000:]}")
    results = {}
    for trial in glob.glob(os.path.join(work, "jobs", f"reverify_{args.split}", "*", "")):
        name = os.path.basename(os.path.dirname(trial)).rsplit("__", 1)[0]
        result_path = os.path.join(trial, "verifier", "result.json")
        if os.path.isfile(result_path):
            results[name] = json.load(open(result_path, encoding="utf-8"))

    status = Counter()
    for name, row in names.items():
        result = results.get(name)
        if result is None:
            verdict = "error"
        elif result.get("passed"):
            verdict = "passes_hardened"
        elif (result.get("failure") or {}).get("kind") == row["failure_kind"]:
            verdict = "agrees"
        else:
            verdict = "kind_changed"
        status[verdict] += 1
        row["reverify"] = {"status": verdict, "at": time.strftime("%Y-%m-%d %H:%M:%S"), "work_dir": os.path.relpath(work, PROJECT_ROOT)}
        if result is not None and verdict != "passes_hardened":
            row.setdefault("round1_result_unhardened", row["round1_result"])
            row["round1_result"] = result
            row["failure_kind"] = (result.get("failure") or {}).get("kind")

    os.makedirs(os.path.join(PROJECT_ROOT, "outputs", "superseded"), exist_ok=True)
    shutil.copy(path, os.path.join(PROJECT_ROOT, "outputs", "superseded", f"starters_{args.split}_before_reverify.jsonl"))
    with open(path, "w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    summary = {"split": args.split, "starters": len(rows), "status": dict(status),
               "seconds": round(time.monotonic() - started, 1), "work_dir": os.path.relpath(work, PROJECT_ROOT)}
    manifest_path = os.path.join(DATA, f"starters_{args.split}_manifest.json")
    manifest = json.load(open(manifest_path, encoding="utf-8"))
    manifest["hardened_reverification"] = summary
    with open(manifest_path, "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2)
        handle.write("\n")
    print(json.dumps(summary, indent=2))
    changed = [(r["problem_id"], r["submission_id"], r["reverify"]["status"]) for r in rows if r["reverify"]["status"] != "agrees"]
    print("not agreeing:", changed[:40])


if __name__ == "__main__":
    main()
