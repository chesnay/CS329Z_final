"""Export each episode of a run's trace.jsonl to one ATIF-v1.7 file (P7).

Off the critical path: runs after the fact from the JSON Lines record.

    uv run --no-sync python scripts/export_atif.py outputs/runs/RUN_ID
"""

import argparse
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.episode.trace import read_trace, to_atif  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("run_dir")
    args = parser.parse_args()
    records = read_trace(os.path.join(args.run_dir, "trace.jsonl"))
    out = os.path.join(args.run_dir, "atif")
    os.makedirs(out, exist_ok=True)
    count = 0
    for episode in (r for r in records if r["type"] == "episode"):
        rounds = sorted(
            (r for r in records if r["type"] == "round" and r["episode_id"] == episode["episode_id"]),
            key=lambda r: r["round"],
        )
        trajectory = to_atif(episode, rounds)
        name = episode["episode_id"].replace(":", "__").replace("/", "_") + ".json"
        with open(os.path.join(out, name), "w", encoding="utf-8") as handle:
            handle.write(trajectory.model_dump_json(indent=2, exclude_none=True))
        count += 1
    print(f"{count} episodes exported to {os.path.relpath(out, PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
