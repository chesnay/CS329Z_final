"""Lessons distilled from memory records (build plan W8; DECISIONS D6 parts 3 and 5).

1. Records are grouped by tag and failure kind; a record belongs to one group
   per tag of its problem. A group is used only if it covers at least
   ``MIN_PROBLEMS`` distinct Train problems; otherwise its records go to a
   group by failure kind alone (the fallback group).
2. For each group, the frozen teacher model sees records whose feedback was
   followed by a pass and records whose feedback was not, and writes at most
   ``MAX_PER_GROUP`` lessons, each citing the records that support it.
3. Support is checked against the cited record IDs: only IDs that exist in
   the group count, and a lesson is kept only if they cover at least
   ``MIN_PROBLEMS`` distinct problems. Lessons containing code are dropped;
   duplicates are merged.
4. Every lesson starts as ``pending_review``; only lessons a researcher marks
   ``approved`` enter a snapshot.
"""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from typing import Any

from tagent.agents.gatekeeper import code_reason
from tagent.memory.records import Record

MIN_PROBLEMS = 3
MAX_PER_GROUP = 5
FALLBACK = "*"  # tag used for failure-kind-only groups
DISTILL_PROMPT_VERSION = "1"

DISTILL_SYSTEM = (
    "You are an experienced programming teacher reviewing your own past feedback, "
    "to write short lessons for future feedback on other problems."
)

DISTILL_PROMPT = """These are feedback messages given to students whose Python programs failed with {kind} on problems tagged "{tag}". After each message, the student revised the program; the outcome is shown.

{records}

Write at most {max_lessons} lessons about giving feedback in such cases: what distinguishes feedback that was followed by a pass from feedback that was not. Each lesson must be general (useful on other problems), one or two sentences, contain no code, and not mention any specific problem. Cite the IDs of the records that support each lesson; cite only IDs listed above.

Reply as JSON: {{"lessons": [{{"text": "...", "supporting_records": ["R1", "R4"]}}]}}"""

DISTILL_SCHEMA = {
    "type": "json_schema",
    "json_schema": {
        "name": "lessons",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "lessons": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "text": {"type": "string"},
                            "supporting_records": {"type": "array", "items": {"type": "string"}},
                        },
                        "required": ["text", "supporting_records"],
                        "additionalProperties": False,
                    },
                }
            },
            "required": ["lessons"],
            "additionalProperties": False,
        },
    },
}


@dataclass
class Lesson:
    lesson_id: str
    tag: str
    failure_kind: str
    text: str
    supporting_records: list[str]
    supporting_problems: int
    helped: int
    not_helped: int
    status: str = "pending_review"  # approved | rejected after review
    review_note: str = ""
    meta: dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "Lesson":
        return cls(**value)


def group_records(records: list[Record], min_problems: int = MIN_PROBLEMS) -> dict[tuple[str, str], list[Record]]:
    """(tag, failure kind) -> records; small groups fall back to (FALLBACK, kind)."""
    raw: dict[tuple[str, str], list[Record]] = {}
    for record in records:
        for tag in record.tags or ("(none)",):
            raw.setdefault((tag, record.failure_kind), []).append(record)
    groups: dict[tuple[str, str], list[Record]] = {}
    for (tag, kind), members in sorted(raw.items()):
        if len({r.problem_id for r in members}) >= min_problems:
            groups[(tag, kind)] = members
        else:
            fallback = groups.setdefault((FALLBACK, kind), [])
            fallback.extend(r for r in members if r not in fallback)
    return groups


def distill_prompt(tag: str, kind: str, members: list[Record]) -> tuple[str, dict[str, Record]]:
    """The prompt and the short IDs (R1, R2, ...) it uses for records."""
    ids = {f"R{index}": record for index, record in enumerate(members, start=1)}
    blocks = []
    for short, record in ids.items():
        outcome = "followed by a pass" if record.outcome == "passed" else f"not followed by a pass ({record.next_failure})"
        blocks.append(f"[{short}] Feedback: {record.feedback}\nOutcome: {outcome}")
    tag_text = "any topic" if tag == FALLBACK else tag
    prompt = DISTILL_PROMPT.format(
        kind=kind.replace("_", " "), tag=tag_text, records="\n\n".join(blocks), max_lessons=MAX_PER_GROUP
    )
    return prompt, ids


def _normalized(text: str) -> str:
    return re.sub(r"\W+", " ", text.lower()).strip()


def validate(
    tag: str, kind: str, reply_text: str, ids: dict[str, Record], min_problems: int = MIN_PROBLEMS
) -> tuple[list[Lesson], list[dict[str, Any]]]:
    """Kept lessons and the reasons others were dropped. Malformed replies keep nothing."""
    try:
        items = json.loads(reply_text)["lessons"]
    except (ValueError, KeyError, TypeError):
        return [], [{"reason": "malformed reply"}]
    kept: list[Lesson] = []
    dropped: list[dict[str, Any]] = []
    seen: set[str] = set()
    for item in items[: MAX_PER_GROUP * 2]:
        text = str(item.get("text") or "").strip()
        cited = [ids[c] for c in item.get("supporting_records") or [] if c in ids]
        problems = {record.problem_id for record in cited}
        if not text:
            dropped.append({"text": text, "reason": "empty"})
        elif code_reason(text):
            dropped.append({"text": text, "reason": "contains code"})
        elif len(problems) < min_problems:
            dropped.append({"text": text, "reason": f"supported by {len(problems)} problems"})
        elif _normalized(text) in seen:
            dropped.append({"text": text, "reason": "duplicate"})
        else:
            seen.add(_normalized(text))
            kept.append(
                Lesson(
                    lesson_id=f"{tag}|{kind}|{len(kept) + 1}",
                    tag=tag,
                    failure_kind=kind,
                    text=text,
                    supporting_records=sorted({r.record_id for r in cited}),
                    supporting_problems=len(problems),
                    helped=sum(1 for r in cited if r.outcome == "passed"),
                    not_helped=sum(1 for r in cited if r.outcome != "passed"),
                    meta={"prompt_version": DISTILL_PROMPT_VERSION},
                )
            )
        if len(kept) == MAX_PER_GROUP:
            break
    return kept, dropped


async def distill(client, records: list[Record], min_problems: int = MIN_PROBLEMS) -> tuple[list[Lesson], list[dict[str, Any]]]:
    """Distil lessons for every group. ``client`` is the frozen teacher's ModelClient."""
    lessons: list[Lesson] = []
    report: list[dict[str, Any]] = []
    for (tag, kind), members in group_records(records, min_problems).items():
        if not any(r.outcome == "passed" for r in members):
            report.append({"group": [tag, kind], "skipped": "no record followed by a pass"})
            continue
        prompt, ids = distill_prompt(tag, kind, members)
        reply = await client.complete(
            prompt, call_name=f"distill_{tag}_{kind}".replace(" ", "_").replace("*", "fallback"),
            system=DISTILL_SYSTEM, response_format=DISTILL_SCHEMA,
        )
        kept, dropped = validate(tag, kind, reply.text, ids, min_problems)
        lessons.extend(kept)
        report.append({"group": [tag, kind], "records": len(members), "kept": len(kept), "dropped": dropped,
                       "call": reply.as_record()})
    return lessons, report
