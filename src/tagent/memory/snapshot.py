"""Frozen memory snapshots and the per-round memory provider (build plan W8; handover D8).

A snapshot is a directory with ``records.jsonl``, ``lessons.jsonl``, and
``manifest.json`` (counts, source runs, creation time, content hash). Files
are made read-only when written; loading recomputes the hash and refuses a
snapshot whose content changed. The hash is written into every trace.

``MemoryProvider`` builds the memory section for one round of a memory
condition (A1-R, A1-L, A1-2, A1-P) from a snapshot. Records always show
their outcome, so pools (a) and (b) differ only in which records can be
retrieved (D6 part 1).
"""

from __future__ import annotations

import hashlib
import json
import os
import stat
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from tagent.memory.lessons import Lesson
from tagent.memory.records import Record, pools
from tagent.memory.retrieval import PLACEBO_EXCLUDE, placebo, record_index, render_memory, retrieve_records, select_lessons

# D6 item 5 (A1-2 allocation) is Andrew's decision; "union" (A1-R's records plus
# A1-L's lessons) is the recommendation that keeps the RQ2 2x2 components identical.
A12_ALLOCATION = "union"
MEMORY_CONDITIONS = ("A1-R", "A1-L", "A1-2", "A1-P")


def _lines(items: list[dict[str, Any]]) -> str:
    return "".join(json.dumps(item, ensure_ascii=False, sort_keys=True) + "\n" for item in items)


def content_hash(records: list[Record], lessons: list[Lesson]) -> str:
    digest = hashlib.sha256()
    digest.update(_lines([r.as_dict() for r in records]).encode())
    digest.update(_lines([l.as_dict() for l in lessons]).encode())
    return digest.hexdigest()


def write_snapshot(path: str | Path, records: list[Record], lessons: list[Lesson], sources: dict[str, Any]) -> str:
    path = Path(path)
    if path.exists():
        raise FileExistsError(f"{path} exists; a snapshot is written once")
    path.mkdir(parents=True)
    value = content_hash(records, lessons)
    files = {
        "records.jsonl": _lines([r.as_dict() for r in records]),
        "lessons.jsonl": _lines([l.as_dict() for l in lessons]),
        "manifest.json": json.dumps({
            "content_sha256": value,
            "created": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "records": len(records),
            "pool_a": sum(1 for r in records if r.outcome == "passed"),
            "lessons": len(lessons),
            "lessons_approved": sum(1 for l in lessons if l.status == "approved"),
            "sources": sources,
        }, indent=2) + "\n",
    }
    for name, text in files.items():
        file = path / name
        file.write_text(text, encoding="utf-8")
        os.chmod(file, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
    return value


@dataclass(frozen=True)
class Snapshot:
    path: str
    content_sha256: str
    records: tuple[Record, ...]
    lessons: tuple[Lesson, ...]


def load_snapshot(path: str | Path) -> Snapshot:
    path = Path(path)
    records = [Record.from_dict(json.loads(l)) for l in (path / "records.jsonl").read_text(encoding="utf-8").splitlines() if l]
    lessons = [Lesson.from_dict(json.loads(l)) for l in (path / "lessons.jsonl").read_text(encoding="utf-8").splitlines() if l]
    manifest = json.loads((path / "manifest.json").read_text(encoding="utf-8"))
    value = content_hash(records, lessons)
    if value != manifest["content_sha256"]:
        raise ValueError(f"snapshot {path} changed since it was written")
    return Snapshot(str(path), value, tuple(records), tuple(lessons))


class MemoryProvider:
    """Memory section for each round of one memory condition."""

    def __init__(
        self, snapshot: Snapshot, condition: str, pool: str, placebo_exclude: int = PLACEBO_EXCLUDE,
    ):
        if condition not in MEMORY_CONDITIONS:
            raise ValueError(f"{condition} has no memory")
        if pool not in ("a", "b"):
            raise ValueError("pool is 'a' or 'b'")
        self.snapshot, self.condition, self.pool = snapshot, condition, pool
        self.placebo_exclude = placebo_exclude
        self.pools = pools(list(snapshot.records))
        self.lessons = list(snapshot.lessons)
        self.indexes = {name: record_index(records) for name, records in self.pools.items()}

    def __call__(
        self, problem: dict[str, Any], case_id: str, failure_kind: str, program: str, query: str
    ) -> dict[str, Any]:
        """``query`` is the teacher's diagnosis of the current case (evidence if unreadable)."""
        tags = list(problem.get("tags") or [])
        records: list[Record] = []
        lessons: list[Lesson] = []
        if self.condition in ("A1-R", "A1-2"):
            records = retrieve_records(
                self.indexes[self.pool], self.pools[self.pool], problem, case_id, failure_kind, query
            )
        if self.condition in ("A1-L", "A1-2"):
            lessons = select_lessons(self.lessons, tags, failure_kind)
        if self.condition == "A1-P":
            n = len(select_lessons(self.lessons, tags, failure_kind))
            records, lessons = placebo(
                self.indexes["a"], problem, case_id, failure_kind, query, self.pools["a"], self.lessons, n,
                exclude_nearest=self.placebo_exclude,
            )
        return {
            "snapshot_hash": self.snapshot.content_sha256,
            "condition": self.condition,
            "pool": self.pool,
            "allocation": A12_ALLOCATION if self.condition == "A1-2" else None,
            "query": query,
            "records": [r.record_id for r in records],
            "lessons": [l.lesson_id for l in lessons],
            "text": render_memory(records, lessons, show_outcome=True),
        }
