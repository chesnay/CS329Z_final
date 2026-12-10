"""Classify every selected starter's source language with Andrew's classifier (data quality).

About 1.9% of the Codeforces submissions declared Python 3 are not usable
Python 3 (Andrew's report Tagent_20261130T064915Z). This applies his static
classifier (``tagent.data.source_language``, copied unchanged from
``andrew/prototype01``) and his provisional policy (eligibility.py
DEFAULT_POLICY, 2026-11-29) to our starters. Nothing is run; the text is parsed
and pattern-matched only.

    uv run --no-sync python scripts/check_starter_language.py            # report only
    uv run --no-sync python scripts/check_starter_language.py --label    # also write the label into each row

The label is stored per row as ``source_language``:
{classification, detected_language, reason_codes, status, rules_version, policy_version}.
"""

import argparse
import json
import os
import sys
from collections import Counter

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.data.language_policy import POLICY_VERSION, language_label  # noqa: E402
from tagent.data.source_language import RULES_VERSION  # noqa: E402

DATA = os.path.join(PROJECT_ROOT, "data", "splits", "codeforces")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--splits", nargs="*", default=["dev", "train", "test"])
    parser.add_argument("--label", action="store_true", help="write the label into each starter row")
    args = parser.parse_args()
    if sys.version_info[:2] != (3, 12):
        raise SystemExit("run with Python 3.12, the sandbox's version, so 'parses' means 'parses where it runs'")
    report = {}
    for split in args.splits:
        path = os.path.join(DATA, f"starters_{split}.jsonl")
        with open(path, encoding="utf-8") as handle:
            rows = [json.loads(line) for line in handle if line.strip()]
        not_eligible = []
        for row in rows:
            label = language_label(row["source"])
            if args.label:
                row["source_language"] = label
            if label["status"] != "eligible":
                not_eligible.append({"problem_id": row["problem_id"], "rank": row["rank"],
                                     "submission_id": row["submission_id"], "failure_kind": row["failure_kind"],
                                     **{k: label[k] for k in ("classification", "detected_language", "status")}})
        report[split] = {
            "starters": len(rows),
            "classification": dict(Counter(language_label(r["source"])["classification"] for r in rows)),
            "not_eligible": not_eligible,
        }
        if args.label:
            with open(path, "w", encoding="utf-8") as handle:
                for row in rows:
                    handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    out = os.path.join(PROJECT_ROOT, "outputs", "starter_language_check.json")
    with open(out, "w", encoding="utf-8") as handle:
        json.dump({"rules_version": RULES_VERSION, "policy_version": POLICY_VERSION, "splits": report}, handle, indent=2)
    for split, part in report.items():
        print(split, part["starters"], part["classification"],
              "not eligible:", Counter((r["status"], r["classification"]) for r in part["not_eligible"]))
    print(f"details: {os.path.relpath(out, PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
