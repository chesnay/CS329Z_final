"""Declared analyses of the Llama 3.2 1B and 3B student runs on Test (exploratory).

Analyses as fixed in DECISIONS.md (2026-12-04, "Llama 3.2 3B student on Test"
and "Llama 3.2 1B student on Test", declared before they start): B - A and
C - B (A = A1-0, B = A1-1, C = A1-2 with record pool (a)), on solved within
R = 5 and mean rounds (unsolved = 6), paired by starter, 95% intervals from
the problem-clustered bootstrap with 2,000 resamples
(tagent.episode.outcomes.contrast), no correction for multiplicity.

This differs from scripts/analyze_test.py, which gives C - B 10,000 resamples
and a Holm correction because it is the primary analysis of the main
(Ministral 3B) runs. Run on the Llama traces, analyze_test.py therefore gives
the same differences but slightly different intervals and p-values; this
script writes the files the report cites:

    uv run --no-sync python scripts/analyze_llama_test.py

writes outputs/analysis/llama_test/llama_1b.json and llama_3b.json.
"""

import argparse
import json
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.episode.outcomes import contrast, outcomes  # noqa: E402

RESAMPLES = 2000
STUDENTS = {"1b": ("Llama 1B", "test_llama_1b"), "3b": ("Llama 3B", "test_llama_3b")}
CONTRASTS = (("B-A", "A1-0", "A1-1"), ("C-B", "A1-1", "A1-2"))
MEASURES = ("solved", "rounds")


def run_outcomes(runs_dir, run):
    with open(os.path.join(runs_dir, run, "trace.jsonl"), encoding="utf-8") as handle:
        return outcomes([json.loads(line) for line in handle if line.strip()])


def analyse(out):
    """The four declared contrasts, in the order of the published files."""
    return {
        f"{name} {measure}": contrast(out[left], out[right], measure, n=RESAMPLES)
        for name, left, right in CONTRASTS
        for measure in MEASURES
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--runs", default="outputs/runs")
    parser.add_argument("--out", default="outputs/analysis/llama_test")
    args = parser.parse_args()

    os.makedirs(args.out, exist_ok=True)
    for key, (label, run) in STUDENTS.items():
        result = {
            "note": f"{label} Test, declared analysis (DECISIONS 2026-12-04), {RESAMPLES} problem-clustered resamples",
            "contrasts": analyse(run_outcomes(args.runs, run)),
        }
        path = os.path.join(args.out, f"llama_{key}.json")
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=2)
        print(f"{path}: " + "; ".join(
            f"{name} {c['difference']:+.3f} [{c['low']:+.3f}, {c['high']:+.3f}] p={c['p']}"
            for name, c in result["contrasts"].items()
        ))


if __name__ == "__main__":
    main()
