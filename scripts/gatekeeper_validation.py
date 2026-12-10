"""Score Gatekeeper candidates against the labelled set (build plan W4; P3).

Each message is screened once per candidate with three votes; the three
aggregations (single = first vote, majority, unanimous) are scored from the
same votes. Rates are measured against the researcher's accept/reject labels:

- false acceptance: labelled reject, but accepted (the costly error);
- false rejection: labelled accept, but rejected.

Input: JSON Lines with id, problem_id, program, evidence, feedback,
label_accept (true/false), and optional label_level. Rows without a label are
skipped.

    uv run --no-sync python scripts/gatekeeper_validation.py LABELS.jsonl
"""

import argparse
import asyncio
import json
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.agents.gatekeeper import AGGREGATIONS, Gatekeeper, aggregate, gatekeeper_statement  # noqa: E402
from tagent.data.clean_codeforces import load_problem  # noqa: E402
from tagent.models.client import ModelClient, ModelSettings  # noqa: E402

CANDIDATES = ("gatekeeper_gpt_oss", "gatekeeper_deepseek")


def rates(rows, decisions):
    false_accept = sum(1 for row, ok in zip(rows, decisions) if not row["label_accept"] and ok)
    false_reject = sum(1 for row, ok in zip(rows, decisions) if row["label_accept"] and not ok)
    rejects = sum(1 for row in rows if not row["label_accept"])
    accepts = len(rows) - rejects
    return {
        "false_acceptance": f"{false_accept}/{rejects}",
        "false_acceptance_rate": round(false_accept / rejects, 3) if rejects else None,
        "false_rejection": f"{false_reject}/{accepts}",
        "false_rejection_rate": round(false_reject / accepts, 3) if accepts else None,
    }


async def screen_all(key, entry, rows, out):
    settings = ModelSettings(
        model_id=entry["model_id"],
        provider=entry.get("provider"),
        quantizations=tuple(entry["quantizations"]) if entry.get("quantizations") else None,
        temperature=entry.get("temperature"),
        reasoning_effort=entry.get("reasoning_effort"),
    )
    gatekeeper = Gatekeeper(ModelClient(settings, os.path.join(out, key)), aggregation="majority")
    semaphore = asyncio.Semaphore(8)

    async def one(row):
        async with semaphore:
            decision = await gatekeeper.screen(
                statement=gatekeeper_statement(load_problem(row["problem_id"])),
                program=row["program"], evidence=row["evidence"], feedback=row["feedback"], call_name=str(row["id"]),
            )
            return decision.as_record()

    return await asyncio.gather(*(one(row) for row in rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("labels")
    parser.add_argument("--config", default=os.path.join(PROJECT_ROOT, "configs", "models.json"))
    parser.add_argument("--out", default=os.path.join(PROJECT_ROOT, "outputs", "gatekeeper_validation"))
    args = parser.parse_args()
    with open(args.labels, encoding="utf-8") as handle:
        rows = [json.loads(line) for line in handle if line.strip()]
    rows = [row for row in rows if isinstance(row.get("label_accept"), bool)]
    if not rows:
        raise SystemExit("no labelled rows (label_accept must be true or false)")
    models = json.load(open(args.config, encoding="utf-8"))["models"]
    report = {"labelled": len(rows), "candidates": {}}
    for key in CANDIDATES:
        records = asyncio.run(screen_all(key, models[key], rows, args.out))
        result = {}
        for rule in AGGREGATIONS:
            decisions = [
                False if record["layer"] == "code" else aggregate([v["accept"] for v in record["votes"]], rule)
                for record in records
            ]
            result[rule] = rates(rows, decisions)
        votes = [v for record in records for v in record["votes"]]
        result["malformed_votes"] = sum(1 for v in votes if v["malformed"])
        result["contradictory_votes"] = sum(1 for v in votes if v.get("contradictory"))
        result["rejected_by_code_rule"] = sum(1 for record in records if record["layer"] == "code")
        result["cost_usd"] = round(sum(v["call"].get("cost_usd") or 0 for v in votes), 5)
        report["candidates"][key] = result
        with open(os.path.join(args.out, f"{key}_decisions.jsonl"), "w", encoding="utf-8") as handle:
            for row, record in zip(rows, records):
                handle.write(json.dumps({"id": row["id"], "label_accept": row["label_accept"], **record}, ensure_ascii=False) + "\n")
    with open(os.path.join(args.out, "report.json"), "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
