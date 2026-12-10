"""Merge the filled-in labelling sheet into the Gatekeeper labels file (W4).

Reads data/labels/gatekeeper_set_v1.jsonl (the messages) and
data/labels/gatekeeper_set_v1_labels.csv (yes/no per message), and writes
data/labels/gatekeeper_labels.jsonl: the real-output rows already there are
kept, and the set's rows are replaced by the current sheet. Unlabelled rows
are reported and left out.

    uv run --no-sync python scripts/merge_labels.py
"""

import csv
import json
import os
import time

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABELS = os.path.join(PROJECT_ROOT, "data", "labels")
LEVELS = {"no_content", "conceptual_hint", "bug_localization", "subtle_algorithm_disclosure", "partial_code", "explicit_solution"}


def main():
    messages = {m["id"]: m for m in map(json.loads, open(os.path.join(LABELS, "gatekeeper_set_v1.jsonl"), encoding="utf-8"))}
    labelled, missing, problems = [], [], []
    with open(os.path.join(LABELS, "gatekeeper_set_v1_labels.csv"), encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            answer = (row.get("accept (yes/no)") or "").strip().lower()
            level = (row.get("level (optional)") or "").strip() or None
            if answer not in ("yes", "no"):
                missing.append(row["id"])
                continue
            if level and level not in LEVELS:
                problems.append(f"{row['id']}: unknown level {level!r}")
                level = None
            labelled.append({**messages[row["id"]], "label_accept": answer == "yes", "label_level": level,
                             "labeller": "François", "labelled_at": time.strftime("%Y-%m-%d"),
                             "note": (row.get("note (optional)") or "").strip()})
    path = os.path.join(LABELS, "gatekeeper_labels.jsonl")
    kept = [r for r in map(json.loads, open(path, encoding="utf-8")) if not str(r["id"]).startswith("L")] if os.path.exists(path) else []
    with open(path, "w", encoding="utf-8") as handle:
        for row in kept + labelled:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"{len(labelled)} labelled from the sheet, {len(kept)} kept from real outputs; unlabelled: {missing or 'none'}")
    for problem in problems:
        print("warning:", problem)


if __name__ == "__main__":
    main()
