"""Memory records built from Train A1-1 episodes (build plan W8; DECISIONS D6 part 1).

One record per round in which teacher feedback was delivered (fallback rounds
give none). A record holds the case as the teacher saw it and what followed:

- problem tags and rating; the failure kind being taught;
- the evidence block; the teacher's diagnosis; the delivered feedback;
- the outcome of the student's next run: ``passed``, ``same_failure``
  (same kind and test), or ``different_failure``.

No code is shown to the teacher from memory: a diagnosis containing code is
dropped (delivered feedback already passed the Gatekeeper's code rule). The
starter program is kept in a private field used only to rank records within a
problem; it is never rendered.

Pool (a) holds passed records; pool (b) holds all records with the outcome
stated (D6 part 1).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from tagent.agents.gatekeeper import code_reason


@dataclass(frozen=True)
class Record:
    record_id: str
    episode_id: str
    problem_id: str
    starter_id: str
    round: int
    title: str
    tags: tuple[str, ...]
    rating: int | None
    failure_kind: str
    evidence: str
    diagnosis: str | None
    feedback: str
    outcome: str  # passed | same_failure | different_failure
    next_failure: str | None  # e.g. "wrong_answer on hidden test 7"
    program_private: str  # ranking only; never rendered

    def as_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["tags"] = list(self.tags)
        return value

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "Record":
        return cls(**{**value, "tags": tuple(value["tags"])})


def _failure(result: dict[str, Any]) -> dict[str, Any]:
    return (result or {}).get("failure") or {}


def describe(result: dict[str, Any]) -> str | None:
    if (result or {}).get("passed"):
        return None
    failure = _failure(result)
    where = f"sample {failure['sample']}" if failure.get("sample") else f"hidden test {failure.get('test')}"
    return f"{failure.get('kind')} on {where}"


def outcome_of(before: dict[str, Any], after: dict[str, Any]) -> str:
    if after.get("passed"):
        return "passed"
    a, b = _failure(before), _failure(after)
    if (a.get("kind"), a.get("test")) == (b.get("kind"), b.get("test")):
        return "same_failure"
    return "different_failure"


def accepted_attempt(round_record: dict[str, Any]) -> dict[str, Any] | None:
    for attempt in round_record.get("teacher_attempts") or []:
        if (attempt.get("gatekeeper") or {}).get("decision") == "accept":
            return attempt
    return None


def build_records(trace: list[dict[str, Any]], problems: dict[str, dict[str, Any]]) -> list[Record]:
    """Records from A1-1 round records of finished episodes, in a stable order."""
    finished = {r["episode_id"] for r in trace if r.get("type") == "episode"}
    rounds = [
        r for r in trace
        if r.get("type") == "round" and r["condition"] == "A1-1" and r["episode_id"] in finished
    ]
    by_episode: dict[str, list[dict[str, Any]]] = {}
    for record in rounds:
        by_episode.setdefault(record["episode_id"], []).append(record)
    records: list[Record] = []
    for eid in sorted(by_episode):
        episode_rounds = sorted(by_episode[eid], key=lambda r: r["round"])
        # The failure taught in round n is the result before it: the starter's for
        # round 1, otherwise the previous round's verifier result.
        previous = None
        for record in episode_rounds:
            before = previous if previous is not None else _round1_result(record)
            previous = record["verifier_result"]
            attempt = accepted_attempt(record)
            if record.get("fallback") or attempt is None or before is None:
                continue
            problem = problems[record["problem_id"]]
            diagnosis = (attempt.get("parsed") or {}).get("diagnosis")
            if diagnosis and code_reason(diagnosis):
                diagnosis = None
            records.append(
                Record(
                    record_id=f"{eid}:r{record['round']}",
                    episode_id=eid,
                    problem_id=record["problem_id"],
                    starter_id=record["starter_id"],
                    round=record["round"],
                    title=problem.get("title") or problem["id"],
                    tags=tuple(problem.get("tags") or ()),
                    rating=problem.get("rating"),
                    failure_kind=_failure(before).get("kind") or "unknown",
                    evidence=record["evidence"],
                    diagnosis=diagnosis,
                    feedback=record["delivered_feedback"],
                    outcome=outcome_of(before, record["verifier_result"]),
                    next_failure=describe(record["verifier_result"]),
                    program_private=record["program_before"],
                )
            )
    return records


def _round1_result(record: dict[str, Any]) -> dict[str, Any] | None:
    """Round 1's starting result, recovered from its evidence block.

    The trace stores the evidence shown, not the starter's stored result; the
    failure kind and test are enough for the outcome comparison.
    """
    evidence = record.get("evidence") or ""
    kinds = {"wrong answer": "wrong_answer", "runtime error": "runtime_error", "time limit exceeded": "timeout"}
    kind = next((value for text, value in kinds.items() if text in evidence), None)
    if kind is None:
        return None
    import re

    sample = re.match(r"Sample (\d+):", evidence)
    hidden = re.search(r"failed hidden test (\d+)", evidence)
    if sample:
        # Samples are the leading official tests in every clean problem, so
        # sample k is test k (checked for all splits on 2026-11-30).
        number = int(sample.group(1))
        return {"passed": False, "failure": {"kind": kind, "sample": number, "test": number}}
    return {"passed": False, "failure": {"kind": kind, "sample": None, "test": int(hidden.group(1)) if hidden else None}}


def pools(records: list[Record]) -> dict[str, list[Record]]:
    return {"a": [r for r in records if r.outcome == "passed"], "b": list(records)}
