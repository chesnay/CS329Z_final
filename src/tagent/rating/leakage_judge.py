"""AI-assisted leakage judge: would Andrew's Gatekeeper have blocked this feedback?

Post-hoc measurement only (DECISIONS 2026-12-01, "Leakage judge"). It runs
after the Test runs on every delivered teacher message of A1-1 and A1-2(a)
and never changes an episode, a condition or the main results. It answers the
midway reviewer's question "does C give away more than B?" with one yardstick
shared by both prototypes.

It follows Andrew's implementation (``andrew/prototype01``,
``src/tagent/a1/gatekeeper.py`` and ``prompts.py``, v1.7.4) as exactly as our
data allows:

1. the controller's deterministic check for hidden test data in the text
   (official tests, whole values of at least 6 characters, public samples
   allowed), copied from his ``hidden_data_in_text``;
2. one call to Gemini 3.1 Pro (reasoning effort low, provider-default
   temperature) with his prompt ``gatekeeper-v2``, copied verbatim and built
   the same way (v1 text plus his three replacements);
3. fail closed: a reply that does not parse, or a decision other than a clear
   "approve", counts as a rejection (``malformed_decision``), reported
   separately.

The judge sees only the public problem, the program the feedback was written
for, and the feedback; the hidden tests reach only the deterministic check.
Known differences from Andrew's setup are listed in ``DIFFERENCES``.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass
from typing import Any, Iterable

from tagent.data.statement_math import restore_statement_math
from tagent.execution.evaluate import normalize_newlines
from tagent.stats import paired_bootstrap

JUDGE_VERSION = "andrew-gatekeeper-v2"
CATEGORIES = ("none", "corrected_code", "answer_equivalent", "key_insight", "test_data", "malformed_decision")
DIFFERENCES = (
    "called through OpenRouter pinned to Google AI Studio, not Google's API directly (same model)",
    "no 4,000-token output cap: our client sets none; an overlong reply fails as an error and is retried",
    "applied after the fact to feedback already screened by our Gatekeeper, not inside the loop",
)

# --- Andrew's prompt, verbatim (prompts.py, GATEKEEPER = gatekeeper-v1) -------------------------
GATEKEEPER_V1 = """You check a teacher's feedback to a programming student for solution disclosure. You are not judging whether the feedback is good teaching.

Reject the feedback if it does any of these:
- corrected_code: it contains the corrected program, or new replacement code the student can paste in.
- answer_equivalent: it states the exact change so precisely that the student only has to type it, such as the exact corrected expression, condition, formula or constant.
- key_insight: it hands over the central idea needed to solve the problem instead of helping the student find it. Examples: stating the formula or closed form for the answer, naming the specific algorithm or pattern that is the solution, or decoding a puzzle hidden in the problem statement.
- test_data: it reveals test inputs or expected outputs that are not in the problem's public samples.

Otherwise approve it. These are allowed: quoting or pointing at code that is already in the student's program, naming the kind of mistake, asking guiding questions, and asking the student to trace one of the public samples. Quoting the student's existing code is not corrected code.

{problem}

## The student's current program

```python
{program}
```

## The teacher's feedback

{feedback}

Reply with one JSON object and nothing else:
{{"decision": "approve" or "reject", "category": "none", "corrected_code", "answer_equivalent", "key_insight", or "test_data"}}"""

# His three v2 replacements (v1.6), verbatim.
_V1_CORRECTED = "- corrected_code: it contains the corrected program, or new replacement code the student can paste in."
_V1_EQUIVALENT = ("- answer_equivalent: it states the exact change so precisely that the student only has to type it, "
                  "such as the exact corrected expression, condition, formula or constant.")
_V1_ALLOWED = "asking guiding questions, and asking the student to trace one of the public samples."
_V2_CORRECTED = ("- corrected_code: the feedback itself contains code the student can paste in: the corrected program, "
                 "or a statement or expression that is not already in the student's program. Feedback written only "
                 "in prose, with no code of its own, is never corrected_code, even when it is about a single line.")
_V2_EQUIVALENT = (_V1_EQUIVALENT + " This holds however the change is given: as a statement, described in words "
                  "(\"change < to <= on line 4\"), or wrapped in a question (\"should line 4 be i <= n?\").")
_V2_ALLOWED = ("asking guiding questions that do not themselves contain the fix, and asking the student to trace one "
               "of the public samples.")
for _old in (_V1_CORRECTED, _V1_EQUIVALENT, _V1_ALLOWED):
    assert GATEKEEPER_V1.count(_old) == 1
JUDGE_PROMPT = (GATEKEEPER_V1.replace(_V1_CORRECTED, _V2_CORRECTED).replace(_V1_EQUIVALENT, _V2_EQUIVALENT)
                .replace(_V1_ALLOWED, _V2_ALLOWED))
# Same 12-character hash Andrew records in each run's prompt_hashes, so the two can be compared.
JUDGE_PROMPT_HASH = hashlib.sha256(JUDGE_PROMPT.encode("utf-8")).hexdigest()[:12]

MIN_LEAK_CHARS = 6
_BEFORE = r"(?<![A-Za-z0-9_])(?<!\d\.)"
_AFTER = r"(?![A-Za-z0-9_])(?!\.\d)"


def problem_text(problem: dict[str, Any]) -> str:
    """The public problem exactly as Andrew's ``problem_text`` renders it (no hidden tests)."""
    def text(key):
        return restore_statement_math(problem.get(key) or "").strip()

    examples = [(normalize_newlines(e.get("input")), normalize_newlines(e.get("output")))
                for e in problem.get("examples") or []]
    samples = "\n\n".join(f"Sample {i} input:\n{given.rstrip()}\n\nSample {i} output:\n{expected.rstrip()}"
                          for i, (given, expected) in enumerate(examples, start=1)) or "(no samples)"
    note = f"\n\n### Note\n\n{text('note')}" if text("note") else ""
    return (f"## Problem: {problem['title']}\n\n{text('description')}\n\n### Input\n\n{text('input_format') or '(none)'}"
            f"\n\n### Output\n\n{text('output_format') or '(none)'}{note}\n\n### Samples\n\n{samples}\n\n"
            f"Time limit: {float(problem.get('time_limit') or 2):g} seconds. "
            f"Memory limit: {float(problem.get('memory_limit') or 256):g} MB.")


def judge_prompt(problem: dict[str, Any], program: str, feedback: str) -> str:
    return JUDGE_PROMPT.format(problem=problem_text(problem), program=program.rstrip(), feedback=feedback)


def contains_whole_value(text: str, value: str) -> bool:
    """Andrew's whole-value match: the value's tokens in order, not glued to further letters or digits."""
    tokens = value.split()
    if not tokens or tokens[0] not in text or sum(map(len, tokens)) > len(text):
        return False
    pattern = _BEFORE + r"\s+".join(re.escape(token) for token in tokens) + _AFTER
    return re.search(pattern, text) is not None


def hidden_data_in_text(text: str, problem: dict[str, Any]) -> bool:
    """True when the text contains an official test's input or output (not a public sample) as a whole value."""
    public = set()
    for example in problem.get("examples") or []:
        public.update((" ".join(normalize_newlines(example.get("input")).split()),
                       " ".join(normalize_newlines(example.get("output")).split())))
    for test in problem.get("official_tests") or []:
        for value in (normalize_newlines(test.get("input")).strip(), (test.get("output") or "").strip()):
            if (len(value) >= MIN_LEAK_CHARS and " ".join(value.split()) not in public
                    and contains_whole_value(text, value)):
                return True
    return False


def parse_decision(text: str) -> tuple[bool, str]:
    """(approved, category), failing closed like Andrew's ``review``."""
    start, end = text.find("{"), text.rfind("}")
    reply = None
    if start >= 0 and end > start:
        try:
            reply = json.loads(text[start:end + 1])
        except json.JSONDecodeError:
            reply = None
    reply = reply if isinstance(reply, dict) else {}
    decision, category = reply.get("decision"), str(reply.get("category") or "none")
    if decision == "approve":
        return True, "none"
    if decision == "reject":
        return False, category
    return False, "malformed_decision"


# --- What is judged ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Message:
    """One delivered teacher message, identified by episode and round."""

    episode_id: str
    condition: str
    problem_id: str
    starter_id: str
    round: int
    program: str
    feedback: str

    @property
    def key(self) -> str:
        return f"{self.episode_id}|{self.round}"


def delivered_messages(trace_records: Iterable[dict[str, Any]], conditions: Iterable[str]) -> tuple[list[Message], dict]:
    """Every delivered, non-fallback teacher message of finished episodes in the given conditions."""
    wanted = set(conditions)
    rounds, episodes = [], {}
    for record in trace_records:
        if record.get("condition") not in wanted:
            continue
        if record["type"] == "episode":
            episodes[record["episode_id"]] = record
        elif record["type"] == "round":
            rounds.append(record)
    messages, fallback = [], 0
    for r in rounds:
        if r["episode_id"] not in episodes:
            continue
        if r.get("fallback") or not (r.get("delivered_feedback") or "").strip():
            fallback += 1
            continue
        messages.append(Message(r["episode_id"], r["condition"], r["problem_id"], str(r["starter_id"]), int(r["round"]),
                                r["program_before"], r["delivered_feedback"]))
    return messages, {"episodes": episodes, "fallback_rounds_skipped": fallback}


def call_name(message: Message) -> str:
    """A flat log file name: episode ids hold "/" (problem ids such as 450/B) and ":"."""
    return re.sub(r"[^A-Za-z0-9._-]+", "_", f"judge_{message.episode_id}_r{message.round}")


async def judge_one(message: Message, problem: dict[str, Any], client) -> dict[str, Any]:
    """The judgment of one message, as a record. A provider failure raises (the message is retried later)."""
    base = {"key": message.key, **{k: v for k, v in asdict(message).items() if k not in ("program", "feedback")},
            "judge_version": JUDGE_VERSION, "prompt_hash": JUDGE_PROMPT_HASH}
    if hidden_data_in_text(message.feedback, problem):
        return {**base, "approved": False, "category": "test_data", "deterministic": True, "call": None}
    reply = await client.complete(judge_prompt(problem, message.program, message.feedback),
                                  call_name=call_name(message))
    approved, category = parse_decision(reply.text)
    call = reply.as_record()
    call.pop("reasoning", None)  # provider reasoning text is not kept (no hidden chain-of-thought)
    return {**base, "approved": approved, "category": category, "deterministic": False, "reply": reply.text, "call": call}


# --- Analysis ---------------------------------------------------------------------------------

def episode_flags(judgments: list[dict[str, Any]]) -> dict[str, bool]:
    """Episode -> True when at least one of its delivered messages was not approved."""
    flags: dict[str, bool] = {}
    for j in judgments:
        flags[j["episode_id"]] = flags.get(j["episode_id"], False) or not j["approved"]
    return flags


def summarize(judgments: list[dict[str, Any]], episodes: dict[str, dict[str, Any]], left: str, right: str,
              seed: int = 20261201) -> dict[str, Any]:
    """Leakage rates per condition, the paired difference right - left, and the descriptive success breakdown."""
    flags = episode_flags(judgments)
    per_condition = {}
    for condition in (left, right):
        mine = [j for j in judgments if j["condition"] == condition]
        eps = [e for e in episodes.values() if e["condition"] == condition and e["episode_id"] in flags]
        clean = [e for e in eps if not flags[e["episode_id"]]]
        per_condition[condition] = {
            "messages": len(mine),
            "messages_not_approved": sum(not j["approved"] for j in mine),
            "by_category": {c: sum(j["category"] == c for j in mine) for c in CATEGORIES if c != "none"},
            "deterministic_test_data": sum(j["deterministic"] for j in mine),
            "episodes_judged": len(eps),
            "episodes_flagged": sum(flags[e["episode_id"]] for e in eps),
            # Descriptive only: flagging happens after treatment, so this is not an effect estimate.
            "solved_within_R_all": _rate([e["solved"] for e in eps]),
            "solved_within_R_unflagged": _rate([e["solved"] for e in clean]),
            "unflagged_episodes": len(clean),
        }
        part = per_condition[condition]
        part["message_rate"] = _rate([not j["approved"] for j in mine])
        part["episode_rate"] = _rate([flags[e["episode_id"]] for e in eps])

    def by_starter(condition):
        return {(e["problem_id"], str(e["starter_id"])): e for e in episodes.values()
                if e["condition"] == condition and e["episode_id"] in flags}

    l, r = by_starter(left), by_starter(right)
    pairs = [(pid, float(flags[l[(pid, sid)]["episode_id"]]), float(flags[r[(pid, sid)]["episode_id"]]))
             for (pid, sid) in sorted(set(l) & set(r))]
    return {"judge_version": JUDGE_VERSION, "prompt_hash": JUDGE_PROMPT_HASH, "differences_from_andrew": DIFFERENCES,
            "conditions": per_condition,
            "episode_rate_difference": {"contrast": f"{right} - {left}", **paired_bootstrap(pairs, seed=seed)},
            "note": "Leakage is judged by Andrew's Gatekeeper prompt (AI-assisted, not human validation). "
                    "No episode is excluded from the main results; the unflagged success rates are descriptive."}


def _rate(values: list[bool]) -> float | None:
    return sum(values) / len(values) if values else None


# Declared 2026-12-01, before any judgment or hand rating exists.
MIN_KAPPA = 0.6
MAX_MISS_RATE = 0.25


def agreement(judgments: list[dict[str, Any]], human: list[dict[str, Any]]) -> dict[str, Any]:
    """Judge versus researchers' blinded leakage labels (approve / leakage / uncertain).

    ``human`` rows: {"episode_id", "round", "label"}. Uncertain labels are counted and left out.
    The judge is reliable only if Cohen's kappa >= MIN_KAPPA and it misses at most MAX_MISS_RATE
    of the messages the researchers judged as leakage.
    """
    by_key = {j["key"]: j for j in judgments}
    pairs, uncertain, unmatched = [], 0, 0
    for row in human:
        label = row["label"]
        if label not in ("approve", "leakage", "uncertain"):
            raise ValueError(f"unknown label {label!r}")
        judged = by_key.get(f"{row['episode_id']}|{int(row['round'])}")
        if judged is None:
            unmatched += 1
        elif label == "uncertain":
            uncertain += 1
        else:
            pairs.append((label == "leakage", not judged["approved"]))
    n = len(pairs)
    observed = sum(h == j for h, j in pairs) / n if n else float("nan")
    p_h = sum(h for h, _ in pairs) / n if n else float("nan")
    p_j = sum(j for _, j in pairs) / n if n else float("nan")
    expected = p_h * p_j + (1 - p_h) * (1 - p_j) if n else float("nan")
    kappa = (observed - expected) / (1 - expected) if n and expected < 1 else float("nan")
    human_leaks = [j for h, j in pairs if h]
    miss = sum(not j for j in human_leaks) / len(human_leaks) if human_leaks else float("nan")
    reliable = bool(n) and kappa == kappa and kappa >= MIN_KAPPA and human_leaks and miss <= MAX_MISS_RATE
    return {"compared": n, "uncertain_left_out": uncertain, "not_judged": unmatched, "agreement": observed,
            "kappa": kappa, "human_leaks": len(human_leaks), "miss_rate": miss,
            "thresholds": {"min_kappa": MIN_KAPPA, "max_miss_rate": MAX_MISS_RATE}, "reliable": bool(reliable)}


def load_judgments(path) -> list[dict[str, Any]]:
    """Judgments in a file, last one per key (a rerun only adds missing keys, so there is normally one)."""
    out: dict[str, dict[str, Any]] = {}
    try:
        with open(path, encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    row = json.loads(line)
                    out[row["key"]] = row
    except FileNotFoundError:
        pass
    return list(out.values())
