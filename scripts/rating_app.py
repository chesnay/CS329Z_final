"""Kiosk app for blinded human rating of feedback pairs (RQ3), on this laptop only.

    uv run --no-sync python scripts/rating_app.py serve --study outputs/human_ratings/rq3_v1 --irb "IRB-12345" [--logo PATH]
    uv run --no-sync python scripts/rating_app.py serve --study outputs/human_ratings/sample_flash_vs_pro --practice
    uv run --no-sync python scripts/rating_app.py summary --study outputs/human_ratings/rq3_v1
    uv run --no-sync python scripts/rating_app.py withdraw --study outputs/human_ratings/rq3_v1 --code 1a2b3c4d

The study folder holds pairs.jsonl (from build_rating_pairs.py) and receives
participants.jsonl, ratings.jsonl, and emails.jsonl. It lives under outputs/,
which Git ignores: participant data is never committed.
"""

import argparse
import json
import os
import sys
from collections import Counter

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.rating.app import Study, serve  # noqa: E402


def load(study_dir):
    with open(os.path.join(study_dir, "pairs.jsonl"), encoding="utf-8") as handle:
        pairs = [json.loads(line) for line in handle if line.strip()]
    return Study(pairs, study_dir)


def summary(study):
    rows = study._read("ratings.jsonl")
    people = study._read("participants.jsonl")
    preferred = Counter()
    for r in rows:
        preferred["same" if r["preference"] == "same" else r[r["preference"]]] += 1
    print(json.dumps({"participants": len(people), "ratings": len(rows),
                      "experience": Counter(p["experience"] for p in people),
                      "preferred": preferred, "emails": len(study._read("emails.jsonl")),
                      "ratings_per_pair": Counter(Counter(r["pair_id"] for r in rows).values())}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("step", choices=["serve", "summary", "withdraw"])
    parser.add_argument("--study", required=True)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--code")
    parser.add_argument("--logo", help="optional header image (png, svg, jpg) you are allowed to use")
    parser.add_argument("--irb", help="IRB protocol or determination reference; required to collect research data")
    parser.add_argument("--practice", action="store_true", help="practice or demo run: no IRB reference, answers are not research data")
    args = parser.parse_args()
    study = load(args.study)
    if args.step == "serve":
        if not (args.irb or args.practice):
            raise SystemExit("ratings may be published, so collecting them needs an IRB determination first "
                             "(docs/ethics/IRB_DETERMINATION_REQUEST.md): pass --irb REFERENCE, or --practice for a trial run")
        if args.irb and args.practice:
            raise SystemExit("choose --irb or --practice, not both")
        serve(study, args.port, args.logo, args.irb)
    elif args.step == "summary":
        summary(study)
    else:
        if not args.code:
            raise SystemExit("--code is required")
        print(json.dumps(study.withdraw(args.code)))


if __name__ == "__main__":
    main()
