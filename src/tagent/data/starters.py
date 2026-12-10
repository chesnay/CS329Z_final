"""Starter-selection rule for A1 episodes (handover D7.2; build plan W5).

One rule for every split. For each problem:

1. eligible submissions have a Codeforces verdict in ``ELIGIBLE_VERDICTS``
   and at least ``MIN_LINES`` non-empty lines; on Test, the starters whose
   outcomes were already seen are excluded;
2. they are ordered at random with a seed derived from the global seed and
   the problem ID, so the order is reproducible and independent per problem;
3. a candidate is skipped when it is an exact or near duplicate (text
   similarity above ``NEAR_DUPLICATE``) of a starter already kept or pending
   for the same problem;
4. a candidate is kept only if it fails in our verifier twice with the same
   failure kind (``qualifies``); otherwise the next candidate is drawn.

This module holds the pure parts of the rule. Running the verifier is done by
``scripts/select_starters.py`` through Harbor.
"""

from __future__ import annotations

import difflib
import hashlib
import random
import re
from typing import Any, Iterable

from tagent.data.language_policy import language_eligible

ELIGIBLE_VERDICTS = frozenset(
    {"WRONG_ANSWER", "RUNTIME_ERROR", "TIME_LIMIT_EXCEEDED", "MEMORY_LIMIT_EXCEEDED", "CHALLENGED"}
)
MIN_LINES = 3
NEAR_DUPLICATE = 0.9
_COMMENT = re.compile(r"^\s*#")


def nonempty_lines(source: str) -> int:
    return sum(1 for line in (source or "").splitlines() if line.strip())


def normalized(source: str) -> str:
    """Code lines only: blank and comment-only lines dropped, whitespace stripped."""
    lines = []
    for line in (source or "").splitlines():
        if not line.strip() or _COMMENT.match(line):
            continue
        lines.append(" ".join(line.split()))
    return "\n".join(lines)


def is_near_duplicate(left: str, right: str, threshold: float = NEAR_DUPLICATE) -> bool:
    a, b = normalized(left), normalized(right)
    if a == b:
        return True
    matcher = difflib.SequenceMatcher(None, a, b, autojunk=False)
    if matcher.real_quick_ratio() <= threshold or matcher.quick_ratio() <= threshold:
        return False
    return matcher.ratio() > threshold


def junk_reason(source: str) -> str | None:
    """Deterministic signs that a submission is not a real program attempt.

    - a Jupyter notebook pasted as the program;
    - filler: one identical code line makes up more than half of the code.
    Syntax errors are not junk: they are genuine bugs to repair.
    """
    text = source or ""
    if '"cell_type"' in text and text.lstrip().startswith("{"):
        return "notebook"
    lines = [line for line in normalized(text).splitlines() if line]
    if len(lines) >= 6:
        most = max(lines.count(line) for line in set(lines))
        if most * 2 > len(lines):
            return "filler"
    return None


def is_eligible(submission: dict[str, Any], excluded_ids: frozenset[str] = frozenset()) -> bool:
    source = submission.get("source") or ""
    return (
        submission.get("verdict") in ELIGIBLE_VERDICTS
        and nonempty_lines(source) >= MIN_LINES
        and junk_reason(source) is None
        and str(submission.get("submission_id")) not in excluded_ids
        and language_eligible(source)  # Andrew's source-language policy (strict: eligible only)
    )


def problem_seed(seed: int, problem_id: str) -> int:
    digest = hashlib.sha256(f"{seed}:{problem_id}".encode()).hexdigest()
    return int(digest[:16], 16)


def candidate_order(
    problem_id: str,
    submissions: Iterable[dict[str, Any]],
    seed: int,
    excluded_ids: frozenset[str] = frozenset(),
) -> list[dict[str, Any]]:
    """Eligible submissions in the reproducible random order used for drawing."""
    eligible = [row for row in submissions if is_eligible(row, excluded_ids)]
    eligible.sort(key=lambda row: int(row["submission_id"]))
    random.Random(problem_seed(seed, problem_id)).shuffle(eligible)
    return eligible


def next_candidates(
    order: list[dict[str, Any]],
    position: int,
    need: int,
    held_sources: list[str],
) -> tuple[list[dict[str, Any]], int, int]:
    """Take up to ``need`` candidates from ``order`` starting at ``position``.

    Near duplicates of ``held_sources`` (kept or pending starters of the same
    problem), and of each other, are skipped. Returns the candidates, the new
    position, and the number skipped as duplicates.
    """
    taken: list[dict[str, Any]] = []
    skipped = 0
    held = list(held_sources)
    while position < len(order) and len(taken) < need:
        row = order[position]
        position += 1
        if any(is_near_duplicate(row["source"], other) for other in held):
            skipped += 1
            continue
        taken.append(row)
        held.append(row["source"])
    return taken, position, skipped


def qualifies(results: list[dict[str, Any] | None]) -> tuple[bool, str]:
    """Kept only when both verifier runs exist, both fail, with the same kind."""
    if len(results) != 2 or any(result is None for result in results):
        return False, "infrastructure"
    if any(result.get("passed") for result in results):
        return False, "passes"
    kinds = [(result.get("failure") or {}).get("kind") for result in results]
    if kinds[0] != kinds[1]:
        return False, "flaky"
    if kinds[0] == "missing_program":
        return False, "infrastructure"
    return True, kinds[0]


def task_name(problem_id: str, submission_id: str) -> str:
    """Same naming as the Harbor exporter: 630/K and 217126120 -> 630_K__217126120."""
    return f"{problem_id.replace('/', '_')}__{submission_id}"


def seen_submission_ids(trial_dir_names: Iterable[str]) -> frozenset[str]:
    """Submission IDs from Harbor trial folder names such as 672_A__72806900__Lm5MHCd."""
    seen = set()
    for name in trial_dir_names:
        parts = name.split("__")
        if len(parts) >= 3 and parts[1].isdigit():
            seen.add(parts[1])
    return frozenset(seen)


# --- Attempt check (DECISIONS: starter attempt check, amends D7.2) -----------
# Before a candidate's verifier runs, one model call asks whether it is a
# genuine attempt at this problem. Data preparation only; not part of any
# experimental condition.

ATTEMPT_VERDICTS = ("genuine", "different_problem", "not_an_attempt")

ATTEMPT_SYSTEM = (
    "You check student submissions for a study of program repair. "
    "Judge only whether the program is an attempt at the given problem; "
    "do not judge whether it is correct."
)

ATTEMPT_PROMPT = """Problem: {title}

Statement:
{statement}

Input:
{input_format}

Output:
{output_format}

Submitted Python program:
<program>
{source}
</program>

Classify the program:
- "genuine": an attempt to solve THIS problem: it reads input in this problem's format and tries to produce this problem's output, even if the formula, idea, or approach is wrong, incomplete, or inefficient. A wrong formula is still "genuine".
- "different_problem": the program was written for another problem: it reads input that does not match this problem's input format, or clearly solves a different task.
- "not_an_attempt": not a real attempt, for example only printing a fixed answer without using the input.

Reply as JSON with "verdict" (one of the three values) and "reason" (one sentence)."""

ATTEMPT_SCHEMA = {
    "type": "json_schema",
    "json_schema": {
        "name": "attempt_check",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "verdict": {"type": "string", "enum": list(ATTEMPT_VERDICTS)},
                "reason": {"type": "string"},
            },
            "required": ["verdict", "reason"],
            "additionalProperties": False,
        },
    },
}


def attempt_prompt(problem: dict[str, Any], source: str) -> str:
    return ATTEMPT_PROMPT.format(
        title=problem.get("title") or problem.get("id"),
        statement=(problem.get("description") or "").strip(),
        input_format=(problem.get("input_format") or "").strip(),
        output_format=(problem.get("output_format") or "").strip(),
        source=source,
    )


def attempt_verdict(text: str) -> tuple[str, str]:
    """Parse the classification. Anything malformed is a rejection ("malformed")."""
    import json

    try:
        value = json.loads(text)
    except ValueError:
        return "malformed", ""
    if not isinstance(value, dict) or value.get("verdict") not in ATTEMPT_VERDICTS:
        return "malformed", ""
    return value["verdict"], str(value.get("reason") or "")
