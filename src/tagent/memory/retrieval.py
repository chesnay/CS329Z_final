"""Retrieval and rendering of memory for the teacher (build plan W8; D6 parts 1, 3–5).

Records (D6 part 4, revised 2026-11-30: retrieval by diagnosis): pooled
records are ranked by BM25 similarity between the teacher's diagnosis of the
current case (teacher step 1) and each record's stored diagnosis (its
feedback if the diagnosis was dropped), records with the same failure kind
first; the best record of each problem is taken until ``K`` problems are
covered; ties break by a fixed hash. Diagnoses are short and technical, so
word overlap tracks the kind of mistake, where whole statements tracked
their stories.

Lessons (D6 parts 3, 5): the approved lessons of every group matching the
case (each of its tags with its failure kind, then the failure-kind fallback
group), deduplicated, at most ``MAX_LESSONS``, tag groups first, then by
support.

Placebo A1-P (D6 part 5): ``K`` records drawn at random (seeded per case)
from pool (a) records of problems outside the ``PLACEBO_EXCLUDE`` problems
nearest by the same diagnosis ranking,
and as many lessons as A1-2(a) would show, drawn from groups not matching the
case's tags.

Everything is deterministic and needs no model call.
"""

from __future__ import annotations

import hashlib
import math
import random
import re
from collections import Counter
from typing import Any

from tagent.data.statement_math import restore_statement_math
from tagent.memory.lessons import FALLBACK, Lesson
from tagent.memory.records import Record

# k = 2 (D6 part 5 rule applied to the v1 retrieval check, DECISIONS 2026-12-02): the
# third-nearest problem was rarely a sensible match. Recorded in each snapshot manifest.
K = 2
MAX_LESSONS = 8
PLACEBO_EXCLUDE = 20
BM25_K1 = 1.5
BM25_B = 0.75
_WORD = re.compile(r"[a-z0-9]+")


def problem_text(problem: dict[str, Any]) -> str:
    return " ".join(
        restore_statement_math(problem.get(key) or "") for key in ("title", "description", "input_format", "output_format")
    )


def tokens(text: str) -> list[str]:
    return _WORD.findall(text.lower())


class BM25:
    """Okapi BM25 over a fixed set of documents (Robertson and Zaragoza, 2009)."""

    def __init__(self, documents: dict[str, str], k1: float = BM25_K1, b: float = BM25_B):
        self.k1, self.b = k1, b
        self.terms = {key: Counter(tokens(text)) for key, text in documents.items()}
        self.lengths = {key: sum(counts.values()) for key, counts in self.terms.items()}
        self.average = sum(self.lengths.values()) / max(len(self.lengths), 1)
        frequency: Counter[str] = Counter()
        for counts in self.terms.values():
            frequency.update(counts.keys())
        n = len(self.terms)
        self.idf = {term: math.log(1 + (n - df + 0.5) / (df + 0.5)) for term, df in frequency.items()}

    def scores(self, query: str) -> dict[str, float]:
        words = tokens(query)
        result = {}
        for key, counts in self.terms.items():
            norm = self.k1 * (1 - self.b + self.b * self.lengths[key] / self.average)
            result[key] = sum(
                self.idf.get(w, 0.0) * counts[w] * (self.k1 + 1) / (counts[w] + norm) for w in words if w in counts
            )
        return result

    def ranked(self, query: str, exclude: set[str] = frozenset()) -> list[str]:
        scores = self.scores(query)
        return sorted((k for k in scores if k not in exclude), key=lambda k: (-scores[k], k))


def _tie(case_id: str, record_id: str) -> str:
    return hashlib.sha256(f"{case_id}|{record_id}".encode()).hexdigest()


def record_index(records: list[Record]) -> BM25:
    """BM25 over records' diagnoses (feedback when the diagnosis was dropped)."""
    return BM25({r.record_id: r.diagnosis or r.feedback for r in records})


def rank_records(
    index: BM25, records: list[Record], problem_id: str, case_id: str, failure_kind: str, query: str
) -> list[Record]:
    """Pooled records of other problems, best first."""
    scores = index.scores(query)
    return sorted(
        (r for r in records if r.problem_id != problem_id),
        key=lambda r: (r.failure_kind != failure_kind, -scores.get(r.record_id, 0.0), _tie(case_id, r.record_id)),
    )


def retrieve_records(
    index: BM25, records: list[Record], problem: dict[str, Any], case_id: str, failure_kind: str, query: str, k: int = K
) -> list[Record]:
    chosen, seen = [], set()
    for record in rank_records(index, records, problem["id"], case_id, failure_kind, query):
        if record.problem_id in seen:
            continue
        seen.add(record.problem_id)
        chosen.append(record)
        if len(chosen) == k:
            break
    return chosen


def select_lessons(lessons: list[Lesson], tags: list[str], failure_kind: str, cap: int = MAX_LESSONS) -> list[Lesson]:
    approved = [lesson for lesson in lessons if lesson.status == "approved"]
    matching = [l for l in approved if l.failure_kind == failure_kind and l.tag in set(tags)]
    fallback = [l for l in approved if l.failure_kind == failure_kind and l.tag == FALLBACK]
    ordered = sorted(matching, key=lambda l: (-l.supporting_problems, l.lesson_id)) + sorted(
        fallback, key=lambda l: (-l.supporting_problems, l.lesson_id)
    )
    seen, chosen = set(), []
    for lesson in ordered:
        key = re.sub(r"\W+", " ", lesson.text.lower()).strip()
        if key not in seen:
            seen.add(key)
            chosen.append(lesson)
    return chosen[:cap]


def placebo(
    index: BM25, problem: dict[str, Any], case_id: str, failure_kind: str, query: str, pool_a: list[Record],
    lessons: list[Lesson], n_lessons: int, k: int = K, exclude_nearest: int = PLACEBO_EXCLUDE,
) -> tuple[list[Record], list[Lesson]]:
    rng = random.Random(int(_tie(case_id, "placebo")[:16], 16))
    near: list[str] = []
    for record in rank_records(index, pool_a, problem["id"], case_id, failure_kind, query):
        if record.problem_id not in near:
            near.append(record.problem_id)
        if len(near) == exclude_nearest:
            break
    excluded = set(near) | {problem["id"]}
    by_problem: dict[str, list[Record]] = {}
    for record in sorted(pool_a, key=lambda r: r.record_id):
        if record.problem_id not in excluded:
            by_problem.setdefault(record.problem_id, []).append(record)
    problems = sorted(by_problem)
    rng.shuffle(problems)
    chosen_records = [rng.choice(by_problem[p]) for p in problems[:k]]
    tags = set(problem.get("tags") or [])
    others = sorted((l for l in lessons if l.status == "approved" and l.tag not in tags and l.tag != FALLBACK),
                    key=lambda l: l.lesson_id)
    chosen_lessons = rng.sample(others, min(n_lessons, len(others)))
    return chosen_records, chosen_lessons


def render_record(record: Record, show_outcome: bool) -> str:
    tags = ", ".join(record.tags) or "none"
    lines = [
        f"Problem \"{record.title}\" (rating {record.rating or 'unrated'}; tags: {tags}).",
        f"The student's program failed: {record.failure_kind.replace('_', ' ')}.",
    ]
    if record.diagnosis:
        lines.append(f"Teacher's diagnosis: {record.diagnosis}")
    lines.append(f"Feedback given: {record.feedback}")
    if show_outcome:
        if record.outcome == "passed":
            lines.append("Outcome: the student's next program passed.")
        else:
            lines.append(f"Outcome: did not help; the next program still failed ({record.next_failure}).")
    return "\n".join(lines)


def render_memory(records: list[Record], lessons: list[Lesson], show_outcome: bool) -> str:
    parts = []
    if records:
        parts.append("Past cases:\n\n" + "\n\n".join(
            f"Case {i}.\n{render_record(r, show_outcome)}" for i, r in enumerate(records, start=1)
        ))
    if lessons:
        parts.append("Lessons:\n" + "\n".join(f"- {lesson.text}" for lesson in lessons))
    return "\n\n".join(parts) if parts else "(no relevant experience)"
