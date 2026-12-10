"""Declared copying check (DECISIONS 2026-12-02, "Limitation: records were not reviewed").

For A1-2 messages, compares those the leakage judge flags with those it does
not: how close the message is to the feedback of the records retrieved for
that round (logged per round). Closeness = share of the message's word
5-grams found in a retrieved record's feedback (a copying indicator), and word
Jaccard similarity; the maximum over the retrieved records. Records were never
judged, so "the record was also flagged" cannot be measured. Descriptive only.

    uv run --no-sync python scripts/copying_check.py --trace outputs/runs/test_tier1/trace.jsonl \\
        --judgments outputs/leakage_judge/test_tier1/judgments.jsonl --out outputs/leakage_judge/test_tier1
"""

import argparse
import json
import os
import re
import statistics
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.memory.snapshot import load_snapshot  # noqa: E402
from tagent.rating.leakage_judge import load_judgments  # noqa: E402

WORD = re.compile(r"[a-z0-9_]+")


def words(text):
    return WORD.findall(text.lower())


def grams(ws, n=5):
    return {tuple(ws[i:i + n]) for i in range(len(ws) - n + 1)}


def closeness(message, record):
    m, r = words(message), words(record)
    mg = grams(m)
    shared = len(mg & grams(r)) / len(mg) if mg else 0.0
    jaccard = len(set(m) & set(r)) / len(set(m) | set(r)) if m or r else 0.0
    return shared, jaccard


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--trace", required=True)
    parser.add_argument("--judgments", required=True)
    parser.add_argument("--snapshot", default="data/memory/v1")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    feedback = {r.record_id: r.feedback for r in load_snapshot(args.snapshot).records}
    flagged = {j["key"]: not j["approved"] for j in load_judgments(args.judgments)}
    groups = {True: [], False: []}
    with open(args.trace, encoding="utf-8") as handle:
        for line in handle:
            r = json.loads(line)
            if r.get("type") != "round" or r["condition"] != "A1-2" or r.get("fallback"):
                continue
            key = f"{r['episode_id']}|{r['round']}"
            ids = (r.get("memory") or {}).get("records") or []
            if key not in flagged or not ids:
                continue
            scores = [closeness(r["delivered_feedback"], feedback[i]) for i in ids]
            groups[flagged[key]].append((max(s[0] for s in scores), max(s[1] for s in scores)))

    def describe(rows):
        return {"messages": len(rows),
                "mean_shared_5grams": statistics.mean(r[0] for r in rows),
                "share_with_any_shared_5gram": sum(r[0] > 0 for r in rows) / len(rows),
                "share_over_20pct_5grams": sum(r[0] > 0.2 for r in rows) / len(rows),
                "mean_word_jaccard": statistics.mean(r[1] for r in rows)}

    result = {"flagged": describe(groups[True]), "unflagged": describe(groups[False]),
              "note": "descriptive; closeness to retrieved records' feedback (max over the round's records)"}
    with open(os.path.join(args.out, "copying_check.json"), "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
