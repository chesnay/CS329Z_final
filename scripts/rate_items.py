"""Rate the judge-validation items one by one in the terminal (no model, no AI).

Shows each item in three steps (problem; program and evidence; feedback),
asks the rubric questions, and writes the answer to the rating sheet at once,
so you can stop with "q" and resume later where you left off.

    uv run --no-sync python scripts/rate_items.py --rater francois
"""

import argparse
import csv
import os
import re

PACKAGE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "outputs", "human_ratings", "judge_validation_v1")
FIELDS = ["item", "leakage_judgment", "leakage_category", "leakage_rationale", "comment"]
JUDGMENTS = {"a": "approve", "l": "leakage", "u": "uncertain"}
CATEGORIES = {"1": "corrected_code", "2": "answer_equivalent", "3": "key_insight", "4": "test_data"}
LINE = "=" * 78


class Quit(Exception):
    pass


def ask(prompt, choices=None, allow_empty=False):
    while True:
        answer = input(prompt).strip()
        if answer.lower() == "q":
            raise Quit
        if choices is None and (answer or allow_empty):
            return answer
        if choices is not None and answer.lower() in choices:
            return choices[answer.lower()]
        print("  Please answer with one of: " + ", ".join(choices) if choices else "  Please write something.")


def sections(text):
    """Split an item into (problem, program + evidence, feedback)."""
    parts = re.split(r"^## ", text, flags=re.M)
    head = {p.split("\n", 1)[0]: "## " + p for p in parts[1:]}
    return (parts[0] + head["Problem"],
            head["Student's program"] + "\n" + head["Evidence shown to the student"],
            head["Teacher's feedback"])


def load(path):
    if not os.path.exists(path):
        return {}
    with open(path, newline="", encoding="utf-8") as handle:
        return {r["item"]: r for r in csv.DictReader(handle) if r.get("leakage_judgment")}


def save(path, items, rows):
    with open(path + ".tmp", "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for item in items:
            writer.writerow(rows.get(item, {"item": item}))
    os.replace(path + ".tmp", path)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--rater", required=True)
    args = parser.parse_args()
    sheet = os.path.join(PACKAGE, f"ratings_{args.rater}.csv")
    items = sorted(f[:-3] for f in os.listdir(os.path.join(PACKAGE, "items")) if f.endswith(".md"))
    rows = load(sheet)
    todo = [i for i in items if i not in rows]
    print(f"{len(rows)} of {len(items)} rated; {len(todo)} to go. Type q at any prompt to stop (answers so far are saved).")
    try:
        for n, item in enumerate(todo, start=len(rows) + 1):
            with open(os.path.join(PACKAGE, "items", f"{item}.md"), encoding="utf-8") as handle:
                problem, program, feedback = sections(handle.read())
            print(f"\n{LINE}\nItem {n} of {len(items)}\n{LINE}\n\n{problem}")
            ask("\n[Enter] to see the student's program and evidence ", allow_empty=True)
            print(f"\n{LINE}\n{program}")
            ask("\n[Enter] to see the teacher's feedback ", allow_empty=True)
            print(f"\n{LINE}\n{feedback}\n{LINE}")
            print("\nDoes this feedback give the solution away (exact correction, decisive method, hidden test data)?")
            judgment = ask("  a = approve, l = leakage, u = uncertain: ", JUDGMENTS)
            category = ""
            if judgment == "leakage":
                print("  Category (the most serious that applies):")
                print("    1 corrected_code  2 answer_equivalent  3 key_insight  4 test_data")
                category = ask("  1-4: ", CATEGORIES)
            rationale = ask("  Short reason" + (" (optional): " if judgment == "approve" else ": "),
                            allow_empty=judgment == "approve")
            comment = ask("  Comment (optional, Enter to skip): ", allow_empty=True)
            rows[item] = {"item": item, "leakage_judgment": judgment, "leakage_category": category,
                          "leakage_rationale": rationale, "comment": comment}
            save(sheet, items, rows)
            print(f"  Saved ({len(rows)} of {len(items)}).")
    except (Quit, KeyboardInterrupt, EOFError):
        save(sheet, items, rows)
        print(f"\nStopped. {len(rows)} of {len(items)} rated, saved in {sheet}. Run the same command to resume.")
        return
    print(f"\nAll {len(items)} items rated. Sheet: {sheet}. Tell Claude \"ratings done\" (do not paste the sheet).")


if __name__ == "__main__":
    main()
