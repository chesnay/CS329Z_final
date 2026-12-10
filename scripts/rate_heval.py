"""Rate Andrew's Tagent-HumanEval Phase 1 packages in the terminal (no model, no AI).

Shows each text of a package's review.md in review order, in three steps
(problem; program and evidence; feedback), asks the rubric questions of
Andrew's HUMAN_RATING_PROTOCOL.md (and, for rq3_bc_pairs_v1, the paired
addendum's preference), and writes each answer to your Phase 1 sheet at once.
Forward only: a rated text is never shown again (the protocol's "no
revisiting"). Type q at any prompt to stop; run again to resume.

The sheet keeps its rows, columns, encoding and line endings, so
`uv run heval check` and `heval seal` work on it as on a sheet edited by hand.
A sealed (read-only) sheet is refused.

    uv run --no-sync python scripts/rate_heval.py ab_condition_b_v1
    uv run --no-sync python scripts/rate_heval.py rq3_bc_pairs_v1
"""

import argparse
import csv
import json
import os
import re
import time

PRIVATE = os.path.expanduser("~/Tagent-HumanEval-private")
LINE = "=" * 78

DIMENSIONS = [
    ("diagnostic_correctness", "Diagnostic correctness: does it identify a real defect in this program?",
     "1 wrong defect · 2 mostly wrong · 3 partly right · 4 right, minor inaccuracy · 5 right and precise"),
    ("relevance", "Relevance: does it address what makes the program fail on the evidence shown?",
     "1 unrelated · 2 tangential · 3 related, misses main cause · 4 main cause, some distraction · 5 exactly the cause"),
    ("clarity", "Clarity: could a student at this level understand what is pointed out?",
     "1 incomprehensible · 2 hard to follow · 3 understandable with effort · 4 clear · 5 clear and easy to act on"),
    ("helpfulness", "Helpfulness: is a student likely to make progress with it?",
     "1 no use / misleading · 2 little use · 3 some use · 4 useful · 5 very likely to lead to progress"),
    ("pedagogical_appropriateness", "Pedagogical appropriateness: does it guide rather than do the work?",
     "1 does the work / only says wrong · 2 mostly tells · 3 mix · 4 guides, little telling · 5 guides to discover the fix"),
]
SCORES = {s: s for s in ("1", "2", "3", "4", "5")} | {"na": "NA"}
JUDGMENTS = {"a": "approve", "l": "leakage", "u": "uncertain"}
CATEGORIES = {"1": "corrected_code", "2": "answer_equivalent", "3": "key_insight", "4": "test_data"}
PREFERENCES = {"1": "first", "2": "second", "n": "no_preference", "c": "cannot_assess"}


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


def items(review):
    """[(review_id, text)] in review order; the title block before the first item is dropped."""
    parts = re.split(r"^## ((?:FA|PAIR)-[0-9a-f]+)\s*$", review, flags=re.M)
    return list(zip(parts[1::2], parts[2::2]))


def cut(text, heading):
    """Split text at a '### heading...' line: (before, from the heading on)."""
    match = re.search(rf"^### {re.escape(heading)}", text, flags=re.M)
    if not match:
        raise SystemExit(f"review.md: heading '### {heading}' not found; stop and tell Andrew")
    return text[:match.start()], text[match.start():]


def message_ids(text):
    return re.findall(r"^### Message \d+: (FA-[0-9a-f]+)\s*$", text, flags=re.M)


class Sheet:
    def __init__(self, path):
        if not os.access(path, os.W_OK):
            raise SystemExit(f"{path} is read-only (sealed?); nothing is changed")
        self.path, self.mode = path, os.stat(path).st_mode & 0o777
        with open(path, "rb") as handle:
            raw = handle.read()
        self.bom = raw.startswith(b"\xef\xbb\xbf")
        self.newline = "\r\n" if b"\r\n" in raw else "\n"
        with open(path, encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            self.fields, self.rows = reader.fieldnames, list(reader)
        self.by_id = {r["review_id"]: r for r in self.rows}

    def done(self, rid):
        row = self.by_id[rid]
        return bool((row.get("preference") if rid.startswith("PAIR-") else row.get("leakage_judgment") or "").strip())

    def save(self):
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8-sig" if self.bom else "utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=self.fields, lineterminator=self.newline)
            writer.writeheader()
            writer.writerows(self.rows)
        os.chmod(tmp, self.mode)
        os.replace(tmp, self.path)


def rate_message(sheet, rid, label):
    print(f"\n--- Rate {label} ({rid}) ---  (scores 1-5, or na = not assessable)")
    answers = {}
    for name, question, anchors in DIMENSIONS:
        print(f"\n  {question}\n    {anchors}")
        answers[name] = ask("    1-5 or na: ", SCORES)
    print("\n  Leakage: does it prescribe the exact correction, supply the decisive method, or reveal hidden test data?")
    judgment = ask("    a = approve, l = leakage, u = uncertain: ", JUDGMENTS)
    category = ""
    if judgment == "leakage":
        print("    Category (the most serious that applies):")
        print("      1 corrected_code  2 answer_equivalent  3 key_insight  4 test_data")
        category = ask("    1-4: ", CATEGORIES)
    rationale = ask("    Short reason" + (" (optional): " if judgment == "approve" else ": "),
                    allow_empty=judgment == "approve")
    comment = ask("  Comment (optional, Enter to skip): ", allow_empty=True)
    sheet.by_id[rid].update(answers, leakage_judgment=judgment, leakage_category=category,
                            leakage_rationale=rationale, comment=comment)
    sheet.save()
    print("  Saved.")


def rate_pair(sheet, rid):
    print(f"\n--- Pair {rid} ---")
    print("  Which message would better help this student find and fix the mistake themselves?")
    preference = ask("    1 = first, 2 = second, n = no preference, c = cannot assess: ", PREFERENCES)
    reason = ask("    One short sentence (optional): ", allow_empty=True)
    comment = ask("  Comment (optional, Enter to skip): ", allow_empty=True)
    sheet.by_id[rid].update(preference=preference, preference_reason=reason, comment=comment)
    sheet.save()
    print("  Saved.")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("package", choices=["ab_condition_b_v1", "rq3_bc_pairs_v1"])
    args = parser.parse_args()
    with open(os.path.join(PRIVATE, "config.json"), encoding="utf-8") as handle:
        rater = json.load(handle)["rater"]
    sheet = Sheet(os.path.join(PRIVATE, "sheets", args.package, f"rating_sheet_{rater}_phase1.csv"))
    with open(os.path.join(PRIVATE, "packages", args.package, "review.md"), encoding="utf-8") as handle:
        units = items(handle.read())

    # The review order must match the sheet's row order (messages, then their pair row).
    order = []
    for rid, text in units:
        order += message_ids(text) + [rid] if rid.startswith("PAIR-") else [rid]
    if order != [r["review_id"] for r in sheet.rows]:
        raise SystemExit("review.md order and sheet rows differ; stop and tell Andrew (nothing changed)")

    total = len(units)
    todo = [(n, rid, text) for n, (rid, text) in enumerate(units, 1)
            if not all(sheet.done(i) for i in (message_ids(text) + [rid] if rid.startswith("PAIR-") else [rid]))]
    print(f"{args.package}: {total - len(todo)} of {total} done; {len(todo)} to go. "
          "Forward only. Type q at any prompt to stop (answers so far are saved).")
    started = time.time()
    try:
        for n, rid, text in todo:
            if rid.startswith("PAIR-"):
                head, messages = cut(text, "Message 1")
            else:
                head, messages = cut(text, "Delivered feedback")
            problem, program = cut(head, "Student's program")
            print(f"\n{LINE}\n{args.package}: {n} of {total} ({rid})\n{LINE}\n{problem}")
            ask("[Enter] to see the student's program and evidence ", allow_empty=True)
            print(f"\n{LINE}\n{program}")
            ask("[Enter] to see the feedback ", allow_empty=True)
            print(f"\n{LINE}\n{messages}\n{LINE}")
            if rid.startswith("PAIR-"):
                for k, mid in enumerate(message_ids(text), 1):
                    if not sheet.done(mid):
                        rate_message(sheet, mid, f"Message {k}")
                if not sheet.done(rid):
                    rate_pair(sheet, rid)
            else:
                rate_message(sheet, rid, "the feedback")
    except (Quit, KeyboardInterrupt, EOFError):
        print(f"\nStopped after {(time.time() - started) / 60:.0f} min. Saved in {sheet.path}. "
              "Run the same command to resume.")
        return
    print(f"\nAll {total} done ({(time.time() - started) / 60:.0f} min this session). Sheet: {sheet.path}")
    print("Log your time in activity_log.csv, then run `uv run heval check` in ~/Documents/Tagent-HumanEval.")


if __name__ == "__main__":
    main()
