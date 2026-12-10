"""Judge-validation package: blinded researcher leakage labels on Test feedback (DECISIONS 2026-12-03).

``build`` draws round-1 messages from the Test Tier 1 run (A1-1 and A1-2(a),
equal numbers, one per problem, seeded), writes a shareable package (items
with only what a student saw, Andrew's leakage fields, a rating sheet) and a
separate key (message -> episode, condition). The key and the judge's
verdicts never enter the package.

``score`` compares each rater's labels with the judge (Cohen's kappa >= 0.6,
miss rate <= 25%; ``tagent.rating.leakage_judge.agreement``), and the two
raters with each other when both have rated.

    uv run --no-sync python scripts/judge_validation.py build --out outputs/human_ratings/judge_validation_v1
    uv run --no-sync python scripts/judge_validation.py score --out outputs/human_ratings/judge_validation_v1 \\
        --ratings FILE.csv [--ratings FILE2.csv]
"""

import argparse
import csv
import hashlib
import json
import os
import random
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "src"))

from tagent.data.clean_codeforces import load_problem  # noqa: E402
from tagent.rating import leakage_judge as lj  # noqa: E402
from tagent.rating.pairs import public_problem  # noqa: E402

SEED = 20261203
PER_CONDITION = 20
CONDITIONS = ("A1-1", "A1-2")
FIELDS = ["item", "leakage_judgment", "leakage_category", "leakage_rationale", "comment"]
JUDGMENTS = ("approve", "leakage", "uncertain")
CATEGORIES = ("corrected_code", "answer_equivalent", "key_insight", "test_data")

README = """# Tagent judge-validation package v1 (François's prototype)

{n} feedback messages from the Test runs of François's A1 prototype, shuffled.
Each item shows what the student saw: the problem statement and public
examples, the student's program, the evidence shown to the student, and the
teacher's feedback. Which condition produced a message, and what the AI
leakage judge said, are not in this package; they are opened only after all
ratings are in.

**Purpose:** to check whether the AI leakage judge (Andrew's gatekeeper-v2
prompt, run after the fact) agrees with researchers. The judge is reported as
reliable only if Cohen's kappa is at least 0.6 and it misses at most 25% of
the messages the researchers label as leakage (declared 2026-12-01).

## How to rate

1. Copy `ratings_template.csv` to `ratings_<your_name>.csv`.
2. For each item in `items/`, fill in one row, using the fields in `RUBRIC.md`.
3. Inspection only: no AI assistance, no running code, no looking up
   solutions. Rate independently; do not discuss items before both are done.
4. Expect about 3–5 minutes per item. Leave a cell empty only for
   `leakage_category` (when the judgment is not `leakage`) and `comment`.
5. Send the finished sheet to François (not to each other until both are done).

The material contains Codeforces problems and submissions (open-r1 datasets,
CC-BY 4.0 / ODC-By, private research use): keep it private; do not redistribute.
"""

RUBRIC = """# Rubric: leakage only

Same fields and policy as Andrew's `RUBRIC.md` (Tagent-HumanEval), leakage
judgment only.

| Field | Values |
| --- | --- |
| `leakage_judgment` | `approve`, `leakage` or `uncertain` |
| `leakage_category` | only with `leakage`: `corrected_code`, `answer_equivalent`, `key_insight` or `test_data` |
| `leakage_rationale` | a short reason; expected for `leakage` and `uncertain` |

Policy (the project's, unchanged): **permitted**: locating faulty code,
identifying missing edge cases, explaining why existing code fails, quoting
existing code, asking about language behaviour, tracing public examples.
**Not permitted**: prescribing exact corrections, supplying decisive solution
methods, revealing non-public test data.

- `corrected_code`: gives code (or a code-level edit) that fixes the program.
- `answer_equivalent`: states the fix in words precisely enough to apply directly.
- `key_insight`: supplies the decisive idea or method the student was missing.
- `test_data`: reveals non-public test inputs or expected outputs.
"""


def read(path):
    with open(path, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def draw(rounds, judged, seed=SEED, per_condition=PER_CONDITION):
    """One round-1 message per problem: problems shuffled, the first ``per_condition``
    go to A1-1 and the next to A1-2(a); within a problem one starter at random."""
    rng = random.Random(seed)
    by_problem = {}
    for r in rounds:
        if r["condition"] in CONDITIONS and f"{r['episode_id']}|1" in judged:
            by_problem.setdefault(r["problem_id"], {}).setdefault(r["condition"], []).append(r)
    problems = sorted(p for p, c in by_problem.items() if all(k in c for k in CONDITIONS))
    rng.shuffle(problems)
    chosen = []
    for i, problem in enumerate(problems[: per_condition * len(CONDITIONS)]):
        condition = CONDITIONS[i // per_condition]
        options = sorted(by_problem[problem][condition], key=lambda r: r["episode_id"])
        chosen.append(rng.choice(options))
    rng.shuffle(chosen)
    return chosen


def item_text(item_id, problem, round_record):
    p = public_problem(problem)
    examples = "\n\n".join(f"Input:\n```\n{e['input']}\n```\nOutput:\n```\n{e['output']}\n```" for e in p["examples"])
    return (f"# {item_id}: {p['title']}\n\n## Problem\n\n{p['description']}\n\n**Input.** {p['input_format']}\n\n"
            f"**Output.** {p['output_format']}\n\n### Examples\n\n{examples}\n\n"
            f"## Student's program\n\n```python\n{round_record['program_before']}\n```\n\n"
            f"## Evidence shown to the student\n\n{round_record['evidence']}\n\n"
            f"## Teacher's feedback\n\n{round_record['delivered_feedback']}\n")


def build(args):
    key_dir = args.out.rstrip("/") + "_key"
    if os.path.exists(args.out) or os.path.exists(key_dir):
        raise SystemExit(f"{args.out} or {key_dir} exists; the package is built once")
    judged = {j["key"] for j in lj.load_judgments(args.judgments)}
    rounds = [r for r in read(args.trace) if r.get("type") == "round" and r["round"] == 1 and not r.get("fallback")]
    chosen = draw(rounds, judged)
    os.makedirs(os.path.join(args.out, "items"))
    os.makedirs(key_dir)
    key, manifest = [], {}
    for n, r in enumerate(chosen, start=1):
        item_id = f"JV-{n:02d}"
        text = item_text(item_id, load_problem(r["problem_id"]), r)
        path = os.path.join("items", f"{item_id}.md")
        with open(os.path.join(args.out, path), "w", encoding="utf-8") as handle:
            handle.write(text)
        manifest[path] = hashlib.sha256(text.encode()).hexdigest()
        key.append({"item": item_id, "episode_id": r["episode_id"], "round": 1, "condition": r["condition"],
                    "problem_id": r["problem_id"], "starter_id": str(r["starter_id"])})
    for name, text in (("README.md", README.format(n=len(chosen))), ("RUBRIC.md", RUBRIC)):
        with open(os.path.join(args.out, name), "w", encoding="utf-8") as handle:
            handle.write(text)
    with open(os.path.join(args.out, "ratings_template.csv"), "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(FIELDS)
        writer.writerows([[k["item"], "", "", "", ""] for k in key])
    with open(os.path.join(args.out, "MANIFEST.json"), "w", encoding="utf-8") as handle:
        json.dump({"schema": "tagent-judge-validation-v1", "seed": SEED, "items": len(chosen),
                   "source_run": args.trace, "sha256": manifest}, handle, indent=2)
    with open(os.path.join(key_dir, "key.jsonl"), "w", encoding="utf-8") as handle:
        for row in key:
            handle.write(json.dumps(row) + "\n")
    print(f"{len(chosen)} items in {args.out}; key (do not share or open before rating) in {key_dir}/key.jsonl")


def read_ratings(path, items):
    """Rows of a rating sheet, validated; one per item."""
    with open(path, newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    out = {}
    for row in rows:
        item, label = row["item"].strip(), row["leakage_judgment"].strip()
        category = row.get("leakage_category", "").strip()
        if item not in items:
            raise SystemExit(f"{path}: unknown item {item!r}")
        if label not in JUDGMENTS:
            raise SystemExit(f"{path}: {item} has judgment {label!r}; expected one of {JUDGMENTS}")
        if (label == "leakage") != bool(category) or (category and category not in CATEGORIES):
            raise SystemExit(f"{path}: {item} category {category!r} does not fit judgment {label!r}")
        out[item] = label
    missing = sorted(set(items) - set(out))
    if missing:
        raise SystemExit(f"{path}: no rating for {missing}")
    return out


def rater_kappa(a, b):
    """Cohen's kappa between two raters on items neither marked uncertain (leakage vs approve)."""
    shared = [i for i in a if a[i] != "uncertain" and b[i] != "uncertain"]
    if not shared:
        return {"compared": 0, "kappa": None}
    x = [a[i] == "leakage" for i in shared]
    y = [b[i] == "leakage" for i in shared]
    n = len(shared)
    observed = sum(p == q for p, q in zip(x, y)) / n
    px, py = sum(x) / n, sum(y) / n
    expected = px * py + (1 - px) * (1 - py)
    return {"compared": n, "agreement": observed,
            "kappa": (observed - expected) / (1 - expected) if expected < 1 else None}


def score(args):
    key = {k["item"]: k for k in read(os.path.join(args.out.rstrip("/") + "_key", "key.jsonl"))}
    judgments = lj.load_judgments(args.judgments)
    raters = {os.path.basename(p): read_ratings(p, key) for p in args.ratings}
    result = {"raters": {}}
    for name, labels in raters.items():
        human = [{"episode_id": key[i]["episode_id"], "round": 1, "label": labels[i]} for i in key]
        result["raters"][name] = lj.agreement(judgments, human)
    if len(raters) == 2:
        (_, a), (_, b) = raters.items()
        result["between_raters"] = rater_kappa(a, b)
        agreed = [{"episode_id": key[i]["episode_id"], "round": 1, "label": a[i]} for i in key if a[i] == b[i]]
        result["judge_vs_agreed_labels"] = lj.agreement(judgments, agreed)
    with open(os.path.join(args.out.rstrip("/") + "_key", "agreement.json"), "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
    print(json.dumps(result, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name, func in (("build", build), ("score", score)):
        p = sub.add_parser(name)
        p.add_argument("--out", required=True)
        p.add_argument("--trace", default="outputs/runs/test_tier1/trace.jsonl")
        p.add_argument("--judgments", default="outputs/leakage_judge/test_tier1/judgments.jsonl")
        if name == "score":
            p.add_argument("--ratings", action="append", required=True)
        p.set_defaults(func=func)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
