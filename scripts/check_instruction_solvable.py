"""Check that a stored Codeforces instruction can be solved before students see it.

A pass by Qwen3-Coder 30B-A3B Instruct, or by Qwen2.5-Coder 32B Instruct on the
same instruction, means the stored statement is usable. The parquet row stays
as it is. A failure of the first model is not, by itself, a bad statement.
Qwen2.5-Coder 7B Instruct is no longer on the OpenRouter catalog.

When the 32B model also fails, its next reply proposes one small correction
of the statement fields and a Python 3 program from that text. The correction
is saved only with --write, and only when that program passes every official
test and the new text does not contain a hidden expected output. Samples,
official tests, the editorial, and submissions are not rewritten.

The model sees the description, input format, output format, note, interaction
format, and samples. It does not see hidden tests, an accepted program, or a
failed starter. Dev and test problems are refused. A bare run does not walk
the 200 problems.

The OpenRouter ids are qwen/qwen3-coder-30b-a3b-instruct and
qwen/qwen-2.5-coder-32b-instruct. The catalog is checked once, before the
first completion. The key is OPENROUTER_API_KEY in the assignment2 .env file.
It is not printed.

Each finished problem is appended to data/example_code/instruction_audit.jsonl.

Examples:
    uv run python scripts/check_instruction_solvable.py 114/A 177/F1 255/D
    uv run python scripts/check_instruction_solvable.py 114/A 177/F1 255/D --write
    uv run python scripts/check_instruction_solvable.py --repair200 --write --workers 8
    uv run python scripts/check_instruction_solvable.py --from-solution --write --workers 8
    uv run python scripts/check_instruction_solvable.py --propose --workers 8
    uv run python scripts/check_instruction_solvable.py --solve --workers 8
    uv run python scripts/check_instruction_solvable.py --retry --write --workers 8
    uv run python scripts/check_instruction_solvable.py --retry --write --workers 8 --temperature 0.4

``--from-solution`` reads the unresolved rows of instruction_audit.jsonl. Qwen2.5-Coder
32B sees the shortest accepted program and may correct flattened formulas. Qwen3-Coder
480B then solves the corrected statement without that program. A correction is saved
only when that solve passes, the statement is not shortened, and it does not quote
the solution or a hidden output.

``--propose`` reruns only the problems where that smart solve failed, unless problem
ids are passed. It asks the 32B coder again and saves the candidate text. It does
not call the smart coder and it does not write problems.parquet. A candidate is a
formula repair: the new field is the old field plus only ``^ _ { } $`` and backslash.

``--solve`` asks Qwen3-Coder to solve the stored statement. With no problem ids it
reads instruction_statement_review.jsonl and keeps the rows whose anchor passes.
44/H is left out, because no accepted program passes its stored tests. The working
solution is not shown. problems.parquet is not written.

``--retry`` is the next pass for problems ``--solve`` left unresolved. The 32B coder
sees the anchor program, the accepted program that passes the stored tests, and may
insert math markup. Qwen3-Coder then solves without that program. If the reply is
not a markup-only repair, the solver sees the stored statement again. ``--write``
saves a repair only when that solve passes. ``--temperature`` defaults to 0. A
non-zero temperature writes a separate audit so the temperature-0 rows are not skipped.
"""

import argparse
import http.client
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

import pyarrow.parquet as pq

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.data.codeforces import split_of
from tagent.data.instruction_check import (
    CODER_32B,
    CODER_SMART,
    correct_from_solution,
    ensure_train,
    ids_already_checked,
    propose_from_solution,
    require_models,
    retry_unsolved,
    solve_with_smart,
    run_checks,
    save_statement_updates,
    updates_from_records,
)

DEFAULT_ENV = ".env"
SUBSET_DIR = os.path.join(PROJECT_ROOT, "data", "interim", "codeforces_official_subset")
PROBLEMS_PATH = os.path.join(SUBSET_DIR, "problems.parquet")
SUBMISSIONS_PATH = os.path.join(SUBSET_DIR, "submissions.parquet")
REPAIR200_PATH = os.path.join(PROJECT_ROOT, "data", "splits", "codeforces", "repair200.jsonl")
AUDIT_PATH = os.path.join(PROJECT_ROOT, "data", "example_code", "instruction_audit.jsonl")
FROM_SOLUTION_AUDIT = os.path.join(PROJECT_ROOT, "data", "example_code", "instruction_audit_from_solution.jsonl")
CANDIDATE_AUDIT = os.path.join(PROJECT_ROOT, "data", "example_code", "instruction_audit_candidates.jsonl")
SMART_SOLVE_AUDIT = os.path.join(PROJECT_ROOT, "data", "example_code", "instruction_audit_smart_solve.jsonl")
RETRY_AUDIT = os.path.join(PROJECT_ROOT, "data", "example_code", "instruction_audit_retry.jsonl")
REVIEW_PATH = os.path.join(PROJECT_ROOT, "data", "example_code", "instruction_statement_review.jsonl")
MANIFEST_PATH = os.path.join(PROJECT_ROOT, "data", "interim", "codeforces_official_subset", "manifest.json")
CATALOG_URL = "https://openrouter.ai/api/v1/models"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("problem_id", nargs="*", help="train problem ids, such as 114/A")
    parser.add_argument("--repair200", action="store_true", help="check every problem in repair200.jsonl")
    parser.add_argument("--from-solution", action="store_true",
                        help="correct unresolved statements using the shortest accepted program, then test with Qwen3-Coder")
    parser.add_argument("--propose", action="store_true",
                        help="save a 32B formula candidate for the smart-coder misses; do not write problems.parquet")
    parser.add_argument("--solve", action="store_true",
                        help="ask Qwen3-Coder to solve the stored statement; do not write problems.parquet")
    parser.add_argument("--retry", action="store_true",
                        help="repair unsolved statements from the anchor program, then ask Qwen3-Coder to solve")
    parser.add_argument("--write", action="store_true", help="save an accepted statement correction into problems.parquet")
    parser.add_argument("--workers", type=int, default=1, help="model calls in flight (default 1)")
    parser.add_argument("--temperature", type=float, default=0,
                        help="sampling temperature (default 0). 0.4 is the retry used after temperature 0")
    parser.add_argument("--env-file", default=DEFAULT_ENV)
    parser.add_argument("--audit", default=AUDIT_PATH)
    args = parser.parse_args()

    modes = sum(bool(flag) for flag in (args.propose, args.from_solution, args.solve, args.retry))
    if modes > 1:
        raise SystemExit("Pass only one of --propose, --from-solution, --solve, and --retry.")
    if args.solve and args.write:
        raise SystemExit("--solve does not write problems.parquet")
    if args.propose and args.write:
        raise SystemExit("--propose does not write problems.parquet")
    if args.from_solution and args.audit == AUDIT_PATH:
        args.audit = FROM_SOLUTION_AUDIT
    if args.propose and args.audit == AUDIT_PATH:
        args.audit = CANDIDATE_AUDIT
    if args.solve and args.audit == AUDIT_PATH:
        args.audit = SMART_SOLVE_AUDIT
    if not 0 <= args.temperature <= 1:
        raise SystemExit("--temperature must be from 0 to 1")
    if args.retry and args.audit == AUDIT_PATH:
        args.audit = _retry_audit(args.temperature)
    problem_ids = _problem_ids(
        args.problem_id, args.repair200, args.from_solution, args.propose, args.solve, args.retry
    )
    for problem_id in problem_ids:
        ensure_train(problem_id, split_of(problem_id))

    api_key = _load_openrouter_key(args.env_file)
    catalog = _catalog_ids()
    if args.solve:
        require_models(catalog, (CODER_SMART,))
    elif args.retry:
        require_models(catalog, (CODER_32B, CODER_SMART))
    elif args.propose:
        require_models(catalog, (CODER_32B,))
    elif args.from_solution:
        require_models(catalog, (CODER_32B, CODER_SMART))
    else:
        require_models(catalog)
    audit_rows = _read_audit(args.audit)
    already = _propose_done(audit_rows) if args.propose else ids_already_checked(audit_rows)
    problems = [problem for problem in _load_problems(problem_ids) if problem["id"] not in already]
    if already:
        print(f"skipping {len(already & set(problem_ids))} already checked", flush=True)
    if args.retry:
        sources = _anchor_sources([problem["id"] for problem in problems])
        missing = [problem["id"] for problem in problems if not (sources.get(problem["id"]) or "").strip()]
        if missing:
            raise SystemExit("No anchor program for: " + ", ".join(missing))
        for problem in problems:
            problem["_working_source"] = sources[problem["id"]]
    elif args.from_solution or args.propose:
        sources = _working_sources([problem["id"] for problem in problems])
        for problem in problems:
            problem["_working_source"] = sources.get(problem["id"]) or ""

    saved = []

    def on_record(record):
        if (args.propose or args.solve) and record["status"] == "amended":
            raise SystemExit(f"{record['problem_id']} was marked amended during a read-only pass")
        record["temperature"] = args.temperature
        if record["status"] == "amended":
            save_statement_updates(PROBLEMS_PATH, updates_from_records([record]))
            _note_manifest([record["problem_id"]])
            saved.append(record["problem_id"])
        _append_audit(args.audit, record)
        fields = ",".join(record["diff"]) if record["diff"] else "-"
        reason = ""
        for step in record.get("steps") or []:
            if step.get("role") == "correct" and step.get("reason"):
                reason = step["reason"]
            elif not reason and step.get("reason"):
                reason = step["reason"]
        print(f"{record['problem_id']} {record['status']} {reason} {fields}", flush=True)

    if args.propose:
        check = propose_from_solution
    elif args.solve:
        check = solve_with_smart
    elif args.retry:
        check = retry_unsolved
    elif args.from_solution:
        check = correct_from_solution
    else:
        check = None
    print(f"temperature {args.temperature}, {len(problems)} problems, audit {os.path.basename(args.audit)}", flush=True)
    records = run_checks(
        problems,
        lambda model, prompt: _complete(model, prompt, api_key, args.temperature),
        args.workers,
        on_record,
        write=args.write,
        check=check,
    )
    print(
        f"Checked {len(records)} problems at temperature {args.temperature}, "
        f"saved {len(saved)} statement corrections"
    )


def _problem_ids(given, repair200, from_solution, propose=False, solve=False, retry=False):
    if (propose or solve or retry) and repair200:
        raise SystemExit("Pass problem ids, or no ids to use the default list. --repair200 is the first check.")
    if from_solution and (given or repair200):
        raise SystemExit("Pass --from-solution alone. It reads unresolved rows from the instruction audit.")
    if retry:
        if given:
            return list(given)
        return _unsolved_review_ids(REVIEW_PATH)
    if solve:
        if given:
            return list(given)
        return _anchored_review_ids(REVIEW_PATH)
    if propose:
        if given:
            return list(given)
        return _solver_miss_ids(FROM_SOLUTION_AUDIT)
    if given and repair200:
        raise SystemExit("Pass problem ids or --repair200, not both.")
    if from_solution:
        unresolved = _unresolved_ids(AUDIT_PATH)
        return [problem_id for problem_id in _repair200_ids() if problem_id in unresolved]
    if repair200:
        ids = []
        with open(REPAIR200_PATH, encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    ids.append(json.loads(line)["problem_id"])
        if len(ids) != 200:
            raise SystemExit(f"{REPAIR200_PATH} should contain 200 problems, found {len(ids)}")
        return ids
    if not given:
        raise SystemExit(
            "Pass train problem ids, or --repair200. "
            "Example: uv run python scripts/check_instruction_solvable.py 114/A 177/F1 255/D"
        )
    return list(given)


def _retry_audit(temperature):
    """Temperature 0 keeps the original retry audit. Any other temperature gets its own file."""
    if temperature == 0:
        return RETRY_AUDIT
    label = f"{temperature:.1f}".replace(".", "")
    return os.path.join(
        PROJECT_ROOT, "data", "example_code", f"instruction_audit_retry_t{label}.jsonl"
    )


def _repair200_ids():
    ids = []
    with open(REPAIR200_PATH, encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                ids.append(json.loads(line)["problem_id"])
    return ids


def _unresolved_ids(path):
    latest = {}
    for record in _read_audit(path):
        latest[record["problem_id"]] = record["status"]
    return {problem_id for problem_id, status in latest.items() if status == "unresolved"}


def _solver_miss_ids(path):
    """Unresolved rows whose smart-coder solve step failed. File order, once each."""
    latest = {}
    order = []
    for record in _read_audit(path):
        problem_id = record["problem_id"]
        if problem_id not in latest:
            order.append(problem_id)
        latest[problem_id] = record
    misses = []
    for problem_id in order:
        record = latest[problem_id]
        if record.get("status") != "unresolved":
            continue
        if any(step.get("role") == "solve" and step.get("passed") is False for step in record.get("steps") or []):
            misses.append(problem_id)
    if not misses:
        raise SystemExit(f"No smart-coder misses in {path}")
    return misses


def _anchored_review_ids(path):
    """Unresolved problems whose stored tests accept an accepted program.

    44/H is omitted: every accepted program crashes on the first stored test,
    so a model cannot pass that grade.
    """
    if not os.path.isfile(path):
        raise SystemExit(f"Review file not found: {path}")
    ids = []
    for record in _read_audit(path):
        if record.get("anchor_passes") and record.get("decision") in {"kept", "formula_applied"}:
            ids.append(record["problem_id"])
    if not ids:
        raise SystemExit(f"No anchored problems in {path}")
    return ids


def _unsolved_review_ids(path):
    """Problems the smart coder left unresolved and whose anchor passes."""
    if not os.path.isfile(path):
        raise SystemExit(f"Review file not found: {path}")
    ids = []
    for record in _read_audit(path):
        if record.get("smart_solve") == "unresolved" and record.get("anchor_passes"):
            ids.append(record["problem_id"])
    if not ids:
        raise SystemExit(f"No unsolved anchored problems in {path}")
    return ids


def _anchor_sources(problem_ids):
    """Accepted program recorded as the anchor, not the shortest accepted program."""
    if not problem_ids:
        return {}
    wanted = {}
    for record in _read_audit(REVIEW_PATH):
        if record["problem_id"] in problem_ids and record.get("anchor_submission_id"):
            wanted[record["problem_id"]] = int(record["anchor_submission_id"])
    table = pq.read_table(
        SUBMISSIONS_PATH,
        columns=["problem_id", "submission_id", "source"],
        filters=[("problem_id", "in", list(wanted))],
    )
    sources = {}
    for row in table.to_pylist():
        problem_id = row["problem_id"]
        if problem_id not in wanted:
            continue
        if int(float(row["submission_id"])) == wanted[problem_id] and (row.get("source") or "").strip():
            sources[problem_id] = row["source"]
    return sources


def _propose_done(records):
    """Ids whose latest candidate-audit row should not be asked again.

    ``candidate`` is finished here. ``error`` is retried. The from-solution
    audit uses ``ids_already_checked``, which does not treat ``candidate`` as finished.
    """
    latest = {}
    for record in records:
        latest[record.get("problem_id")] = record.get("status")
    finished = {"usable", "unresolved", "amended", "would_amend", "candidate"}
    return {problem_id for problem_id, status in latest.items() if status in finished}


def _working_sources(problem_ids):
    """Shortest accepted program for each problem, smallest submission id on a tie."""
    if not problem_ids:
        return {}
    table = pq.read_table(
        SUBMISSIONS_PATH,
        columns=["problem_id", "submission_id", "verdict", "source"],
        filters=[("problem_id", "in", problem_ids)],
    )
    best = {}
    for row in table.to_pylist():
        if row["verdict"] != "OK" or not (row.get("source") or "").strip():
            continue
        key = (len(row["source"]), int(row["submission_id"]))
        current = best.get(row["problem_id"])
        if current is None or key < current[0]:
            best[row["problem_id"]] = (key, row["source"])
    return {problem_id: source for problem_id, (_key, source) in best.items()}


def _load_problems(problem_ids):
    table = pq.read_table(PROBLEMS_PATH, filters=[("id", "in", problem_ids)])
    by_id = {row["id"]: row for row in table.to_pylist()}
    missing = [problem_id for problem_id in problem_ids if problem_id not in by_id]
    if missing:
        raise SystemExit("Not in the official subset: " + ", ".join(missing))
    return [by_id[problem_id] for problem_id in problem_ids]


def _load_openrouter_key(env_file):
    if not os.path.isfile(env_file):
        raise SystemExit(f"Env file not found: {env_file}")
    with open(env_file, encoding="utf-8") as handle:
        for line in handle:
            text = line.strip()
            if text.startswith("export "):
                text = text[len("export "):]
            if not text.startswith("OPENROUTER_API_KEY="):
                continue
            value = text.split("=", 1)[1].strip().strip('"').strip("'")
            if not value.startswith("sk-or-v1-"):
                raise SystemExit("OPENROUTER_API_KEY must be an OpenRouter key (sk-or-v1-)")
            return value
    raise SystemExit("OPENROUTER_API_KEY is missing from the env file")


def _catalog_ids():
    request = urllib.request.Request(CATALOG_URL, headers={"Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    return {item["id"] for item in payload.get("data", []) if item.get("id")}


def _read_audit(path):
    if not os.path.isfile(path):
        return []
    records = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                records.append(json.loads(line))
    return records


def _complete(model, prompt, api_key, temperature=0):
    delays = (0, 5, 20)
    for attempt, delay in enumerate(delays, start=1):
        if delay:
            print(f"retry {model} in {delay}s ({attempt}/3)", flush=True)
            time.sleep(delay)
        try:
            return _complete_once(model, prompt, api_key, temperature)
        except urllib.error.HTTPError as error:
            if error.code not in (408, 429, 500, 502, 503, 504) or attempt == len(delays):
                detail = error.read().decode("utf-8", errors="replace")[:500]
                raise SystemExit(f"OpenRouter returned {error.code} for {model}: {detail}") from None
        except (
            TimeoutError,
            urllib.error.URLError,
            json.JSONDecodeError,
            ConnectionError,
            OSError,
            http.client.IncompleteRead,
            http.client.RemoteDisconnected,
        ):
            if attempt == len(delays):
                raise SystemExit(f"OpenRouter call failed for {model} after {attempt} tries") from None
    raise SystemExit(f"OpenRouter call failed for {model}")


def _complete_once(model, prompt, api_key, temperature=0):
    body = json.dumps({
        "model": model,
        "temperature": temperature,
        "messages": [{"role": "user", "content": prompt}],
    }).encode("utf-8")
    request = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=180) as response:
        payload = json.load(response)
    choices = payload.get("choices") or []
    if not choices:
        raise SystemExit(f"OpenRouter returned no choices for {model}")
    return ((choices[0].get("message") or {}).get("content")) or ""


def _append_audit(path, record):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def _note_manifest(problem_ids):
    with open(MANIFEST_PATH, encoding="utf-8") as handle:
        manifest = json.load(handle)
    note = manifest.setdefault("instruction_check", {"script": "scripts/check_instruction_solvable.py", "runs": []})
    note["runs"].append({
        "applied_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "problems": problem_ids,
    })
    temporary = MANIFEST_PATH + ".tmp"
    with open(temporary, "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2)
        handle.write("\n")
    os.replace(temporary, MANIFEST_PATH)


if __name__ == "__main__":
    main()
