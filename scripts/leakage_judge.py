"""AI-assisted leakage judge on delivered feedback (Andrew's Gatekeeper v2, post hoc).

Runs after the Test runs; never changes an episode or the main results.
See ``tagent.rating.leakage_judge`` and DECISIONS 2026-12-01 "Leakage judge".

    # judge every delivered A1-1 and A1-2 message (resumable; stops at the cost ceiling)
    uv run --no-sync python scripts/leakage_judge.py run \\
        --trace outputs/runs/TEST_A1_1/trace.jsonl --trace outputs/runs/TEST_A1_2/trace.jsonl \\
        --conditions A1-1 A1-2 --out outputs/leakage_judge/test_tier1
    # rates per condition, paired difference, descriptive success breakdown
    uv run --no-sync python scripts/leakage_judge.py summary --out outputs/leakage_judge/test_tier1 \\
        --trace ... --trace ... --left A1-1 --right A1-2
    # agreement with the researchers' blinded labels (JSONL: episode_id, round, label)
    uv run --no-sync python scripts/leakage_judge.py agreement --out outputs/leakage_judge/test_tier1 --human FILE
    # confirm the prompt is Andrew's, from a copy of his prompts.py made by a researcher
    uv run --no-sync python scripts/leakage_judge.py check-prompt --andrew-prompts outputs/andrew_prompts.py
"""

import argparse
import asyncio
import json
import os
import runpy
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.rating import leakage_judge as lj  # noqa: E402

JUDGE_MODEL = "judge_andrew"


def read_traces(paths):
    records = []
    for path in paths:
        with open(path, encoding="utf-8") as handle:
            records += [json.loads(line) for line in handle if line.strip()]
    return records


def run(args):
    from tagent.data.clean_codeforces import load_problem
    from tagent.models.client import ModelCallError, ModelClient, ModelSettings

    messages, info = lj.delivered_messages(read_traces(args.trace), args.conditions)
    out_file = os.path.join(args.out, "judgments.jsonl")
    done = {j["key"] for j in lj.load_judgments(out_file)}
    todo = [m for m in messages if m.key not in done]
    print(f"{len(messages)} delivered messages, {len(done)} already judged, {len(todo)} to judge; "
          f"{info['fallback_rounds_skipped']} fallback rounds skipped")
    if args.dry_run or not todo:
        return
    entry = json.load(open(os.path.join(PROJECT_ROOT, "configs", "models.json"), encoding="utf-8"))["models"][JUDGE_MODEL]
    client = ModelClient(ModelSettings(model_id=entry["model_id"], provider=entry.get("provider"),
                                       temperature=entry.get("temperature"),
                                       reasoning_effort=entry.get("reasoning_effort")),
                         os.path.join(args.out, "calls"))
    problems = {pid: load_problem(pid) for pid in {m.problem_id for m in todo}}
    os.makedirs(args.out, exist_ok=True)
    spent_file = os.path.join(args.out, "spent_usd.json")
    spent = json.load(open(spent_file))["usd"] if os.path.exists(spent_file) else 0.0
    state = {"spent": spent, "errors": 0, "written": 0, "stopped": False}
    gate = asyncio.Semaphore(args.workers)

    async def one(message, handle):
        async with gate:
            if state["spent"] >= args.max_cost_usd:
                state["stopped"] = True
                return
            try:
                row = await lj.judge_one(message, problems[message.problem_id], client)
            except ModelCallError as error:
                state["errors"] += 1
                print(f"error {message.key}: {error}", file=sys.stderr)
                return
            state["spent"] += (row["call"] or {}).get("cost_usd") or 0.0
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
            handle.flush()
            state["written"] += 1
            with open(spent_file, "w") as spent_handle:
                json.dump({"usd": state["spent"]}, spent_handle)

    async def main():
        with open(out_file, "a", encoding="utf-8") as handle:
            await asyncio.gather(*(one(m, handle) for m in todo))

    asyncio.run(main())
    print(json.dumps({"written": state["written"], "errors": state["errors"], "spent_usd": round(state["spent"], 4),
                      "stopped_at_cost_ceiling": state["stopped"]}, indent=2))
    if state["errors"] or state["stopped"]:
        print("rerun the same command to judge the remaining messages")


def summary(args):
    _, info = lj.delivered_messages(read_traces(args.trace), [args.left, args.right])
    result = lj.summarize(lj.load_judgments(os.path.join(args.out, "judgments.jsonl")), info["episodes"],
                          args.left, args.right)
    with open(os.path.join(args.out, "summary.json"), "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
    print(json.dumps(result, indent=2))


def agreement(args):
    with open(args.human, encoding="utf-8") as handle:
        human = [json.loads(line) for line in handle if line.strip()]
    result = lj.agreement(lj.load_judgments(os.path.join(args.out, "judgments.jsonl")), human)
    with open(os.path.join(args.out, "agreement.json"), "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
    print(json.dumps(result, indent=2))


def check_prompt(args):
    andrew = runpy.run_path(args.andrew_prompts)["GATEKEEPER_PROMPTS"]["gatekeeper-v2"]
    same = andrew == lj.JUDGE_PROMPT
    print(f"identical to Andrew's gatekeeper-v2: {same} (hash {lj.JUDGE_PROMPT_HASH})")
    if not same:
        raise SystemExit(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("run")
    p.add_argument("--trace", action="append", required=True)
    p.add_argument("--conditions", nargs="+", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--max-cost-usd", type=float, default=45.0, help="approved budget (2026-12-01)")
    p.add_argument("--dry-run", action="store_true", help="count the messages only; no model call")
    p.set_defaults(func=run)
    p = sub.add_parser("summary")
    p.add_argument("--trace", action="append", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--left", required=True)
    p.add_argument("--right", required=True)
    p.set_defaults(func=summary)
    p = sub.add_parser("agreement")
    p.add_argument("--out", required=True)
    p.add_argument("--human", required=True)
    p.set_defaults(func=agreement)
    p = sub.add_parser("check-prompt")
    p.add_argument("--andrew-prompts", required=True)
    p.set_defaults(func=check_prompt)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
