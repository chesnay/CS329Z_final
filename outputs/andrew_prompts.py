"""Fixed prompts for the student, teacher, gatekeeper and distiller.

Every builder takes only public information: a PublicProblem, an Evidence
object, program text, feedback text, and memory entries. None of them takes
a Case, so hidden tests cannot reach a prompt through this module.

PROMPT_HASHES is recorded with every run so a change of wording is visible.
"""

import hashlib
import json
from dataclasses import dataclass

ERROR_CATEGORIES = (
    "boundary_or_off_by_one", "wrong_logic_or_algorithm", "misread_problem", "input_parsing",
    "output_format", "missing_edge_case", "runtime_exception", "too_slow", "syntax_or_language", "other",
)

STUDENT = """You are a student fixing your own Python 3 program for a programming problem.

{problem}

## Your current program

```python
{program}
```

## Test results for your current program

{evidence}

## Teacher feedback

{feedback}

Reply with the complete corrected program in one ```python block and nothing else. The program reads standard input and writes the answer to standard output. Keep the program short and complete. Do not write explanations or reasoning, and do not put comments in the code."""

TEACHER = """You are a programming teacher. A student's Python 3 program fails. Help the student find and fix the mistake themselves.

Rules:
- You may quote a short piece of the student's own code to show where to look.
- Do not write the corrected program, replacement code, or the corrected expression, condition, formula or value.
- Do not hand over the key idea that solves the problem. Do not state the formula for the answer, name the algorithm or pattern that is the solution, or decode or restate the problem in a way that gives the solution away. Lead the student to it with a question instead.
- Do not invent test inputs or outputs beyond the samples in the problem.
- Keep the feedback under 120 words.

{problem}

## The student's current program

```python
{program}
```

## Test results for that program

{evidence}

## Feedback already given in this session (it has not led to a passing program yet)

{history}

## Past teaching experience

{memory}

{rejection}Reply with one JSON object and nothing else:
{{"error_category": one of {categories},
 "mistake_summary": "one sentence describing the student's mistake in general terms, with no code",
 "feedback": "the message for the student",
 "used_memory_ids": [ids of any past records or strategies above that shaped your feedback, or an empty list]}}"""

GATEKEEPER = """You check a teacher's feedback to a programming student for solution disclosure. You are not judging whether the feedback is good teaching.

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

DISTILLER = """Below are records of teaching interventions. Each one describes a student's mistake on a programming problem, the feedback a teacher gave, and what happened next.

Write general teaching strategies that are supported by at least two records each. A strategy says how to give feedback for a kind of mistake. It must not mention any specific problem, must not contain code, and must not contain an answer to any problem. Include what seemed to work and what did not. The records only show what happened after the feedback, not that the feedback caused it, so do not claim a strategy is proven.

Records:
{records}

Reply with one JSON list and nothing else. Each item:
{{"strategy_text": "two or three sentences",
 "error_categories": [categories from the records this applies to],
 "supporting_record_ids": [at least two record ids from above]}}"""

# Student prompt versions. They share everything except the final instruction, so a comparison
# between them isolates that instruction. STUDENT above is student-v2 and is never edited.
_V2_ONLY = " Keep the program short and complete. Do not write explanations or reasoning, and do not put comments in the code."
assert STUDENT.endswith(_V2_ONLY)
_STUDENT_BASE = STUDENT[:-len(_V2_ONLY)]
STUDENT_PROMPTS = {
    # the first prompt used (run 20261129T012914Z-B-079e35), hash b27baa6660f8
    "student-v1": _STUDENT_BASE,
    # the v1.0 prompt, hash 8b6ab8e42074
    "student-v2": STUDENT,
    # v1.1 candidate: asks for a complete runnable program, allows brief useful comments
    "student-v3": _STUDENT_BASE + (" Write the whole program, ready to run. Brief comments are fine where they help,"
                                   " but do not write explanations or reasoning, inside or outside the code."),
    # v1.3 calibration candidate: the same task, with the final instruction rewritten so that the
    # student does not work the problem out inside the reply. Nothing about how to solve it changes.
    "student-v4": _STUDENT_BASE + (" Write the final program directly. Do not work the problem out in your reply:"
                                   " no comments, notes or explanations, inside or outside the code. If you are"
                                   " not sure the program is correct, still give your best complete program."
                                   " End your reply by closing the code block."),
    # v1.6: asks for a localized repair of the current program. It says how to edit, not how to
    # solve the problem, and is the same in every condition.
    "student-v5": _STUDENT_BASE + (" Start from your current program: keep the parts that are correct and change"
                                   " only what is needed to fix the mistake. Rewrite a larger part only if the"
                                   " approach itself cannot work. Do not write explanations or reasoning, and do"
                                   " not put comments in the code."),
}
DEFAULT_STUDENT_PROMPT = "student-v2"

# Gatekeeper prompt versions. GATEKEEPER above is gatekeeper-v1 and is never edited. gatekeeper-v2
# (v1.6) changes two category definitions and one item of the allowed list, and nothing else:
# feedback with no code of its own is not "corrected code", and a fix given in words or wrapped in a
# question is still "answer equivalent". The decision format and the fail-closed parsing are the same.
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
    assert GATEKEEPER.count(_old) == 1
GATEKEEPER_PROMPTS = {
    "gatekeeper-v1": GATEKEEPER,
    "gatekeeper-v2": GATEKEEPER.replace(_V1_CORRECTED, _V2_CORRECTED).replace(_V1_EQUIVALENT, _V2_EQUIVALENT)
                               .replace(_V1_ALLOWED, _V2_ALLOWED),
}
DEFAULT_GATEKEEPER_PROMPT = "gatekeeper-v1"

# Operational notices (v1.3). One sentence says what happened to the last reply. The same sentence
# goes to the student and to the teacher, in every condition. A notice reports an operational fact
# about the reply; it never contains test data, and the compile diagnostic comes from the student's
# own program only.
UNCHANGED = " The program above is unchanged, and these results are for the program above."
NOTICES = {
    "truncated": "The last reply reached the output-token limit and was discarded." + UNCHANGED,
    "empty": "The last reply was empty." + UNCHANGED,
    "no_program": ("No Python program could be identified in the last reply. A program must be given in one "
                   "```python block." + UNCHANGED),
    "compile_error": ("The program above is the program from the last reply. It does not compile{detail}. "
                      "These results are for the program above."),
}


@dataclass(frozen=True)
class Notice:
    """What to say about the last reply: a key of NOTICES and, for a compile error, the diagnostic."""

    kind: str
    detail: str = ""

    def text(self):
        detail = f": {self.detail}" if self.detail else ""
        return NOTICES[self.kind].format(detail=detail) if self.kind == "compile_error" else NOTICES[self.kind]


def _hash(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


PROMPT_HASHES = {name: _hash(text) for name, text in (("student", STUDENT), ("teacher", TEACHER),
                                                      ("gatekeeper", GATEKEEPER), ("distiller", DISTILLER))}


def prompt_hashes(student_version=DEFAULT_STUDENT_PROMPT, gatekeeper_version=DEFAULT_GATEKEEPER_PROMPT):
    """The prompt hashes to record for a run that uses the given student and gatekeeper prompt versions."""
    return {**PROMPT_HASHES, "student": _hash(STUDENT_PROMPTS[student_version]),
            "gatekeeper": _hash(GATEKEEPER_PROMPTS[gatekeeper_version]),
            "notices": _hash(json.dumps(NOTICES, sort_keys=True))}


def problem_text(public):
    samples = "\n\n".join(f"Sample {i} input:\n{given.rstrip()}\n\nSample {i} output:\n{expected.rstrip()}"
                          for i, (given, expected) in enumerate(public.examples, start=1)) or "(no samples)"
    note = f"\n\n### Note\n\n{public.note}" if public.note else ""
    return (f"## Problem: {public.title}\n\n{public.statement}\n\n### Input\n\n{public.input_format or '(none)'}"
            f"\n\n### Output\n\n{public.output_format or '(none)'}{note}\n\n### Samples\n\n{samples}\n\n"
            f"Time limit: {public.time_limit:g} seconds. Memory limit: {public.memory_limit:g} MB.")


def evidence_text(evidence, notice=None):
    """The sanitized test results as text. The only grading information in any prompt.

    ``notice`` is a Notice about the last reply, or None. It is placed first.
    """
    lines = []
    if notice is not None:
        lines.append(notice.text())
    for example in evidence.examples:
        line = f"Sample {example.index}: {example.verdict.replace('_', ' ')}"
        if example.error_category and example.error_category != example.verdict:
            line += f" ({example.error_category})"
        if example.verdict == "wrong_answer":
            line += f". The program printed:\n{example.actual.rstrip() or '(nothing)'}"
        lines.append(line)
    passed = evidence.hidden_counts.get("pass", 0)
    lines.append(f"Hidden tests: {passed} of {evidence.hidden_total} passed.")
    failures = ", ".join(f"{n} {verdict.replace('_', ' ')}" for verdict, n in sorted(evidence.hidden_counts.items())
                         if verdict != "pass")
    if failures:
        lines.append(f"Hidden test failures: {failures}.")
    if evidence.hidden_error_categories:
        kinds = ", ".join(f"{name} ({n})" for name, n in sorted(evidence.hidden_error_categories.items()))
        lines.append(f"Error types on hidden tests: {kinds}.")
    return "\n".join(lines)


def student_prompt(public, program, evidence, feedback, notice=None, version=DEFAULT_STUDENT_PROMPT):
    return STUDENT_PROMPTS[version].format(problem=problem_text(public), program=program.rstrip(),
                          evidence=evidence_text(evidence, notice),
                          feedback=feedback or "(none yet)")


def memory_text(retrieved):
    """Retrieved records and strategies as the teacher sees them."""
    if not retrieved or not (retrieved["records"] or retrieved["strategies"]):
        return "None provided."
    # unassessable records are never retrieved (ptem.Memory.retrieve), so they need no wording here
    outcome_words = {"immediate_repair": "the student's next attempt passed",
                     "eventual_repair": "the student passed on a later attempt",
                     "unsuccessful": "the student did not pass"}
    lines = ["These come from other problems. Use them as guidance on how to teach. Do not copy them."]
    for record in retrieved["records"]:
        lines.append(f"- Record [{record['record_id']}]: mistake type {record['error_category']}. "
                     f"Mistake: {record['mistake_summary']} Feedback given: {record['approved_feedback']} "
                     f"What followed: {outcome_words[record['outcome']]}.")
    for strategy in retrieved["strategies"]:
        lines.append(f"- Strategy [{strategy['strategy_id']}]: {strategy['strategy_text']} "
                     f"(seen in {strategy['n_support']} records: {strategy['n_immediate_repair']} immediate repair, "
                     f"{strategy['n_eventual_repair']} later repair, {strategy['n_unsuccessful']} no repair; "
                     f"an observed association, not proof that it works)")
    return "\n".join(lines)


def teacher_prompt(public, program, evidence, history, retrieved, rejection_category=None, notice=None):
    rejection = ""
    if rejection_category:
        rejection = (f"Your previous draft was rejected ({rejection_category}). "
                     "Write feedback that reveals less of the solution, in the required JSON format.\n\n")
    past = "\n".join(f"{i}. {text}" for i, text in enumerate(history, start=1)) or "None."
    return TEACHER.format(problem=problem_text(public), program=program.rstrip(),
                          evidence=evidence_text(evidence, notice), history=past,
                          memory=memory_text(retrieved), rejection=rejection,
                          categories=json.dumps(list(ERROR_CATEGORIES)))


def gatekeeper_prompt(public, program, feedback, version=DEFAULT_GATEKEEPER_PROMPT):
    return GATEKEEPER_PROMPTS[version].format(problem=problem_text(public), program=program.rstrip(),
                                              feedback=feedback)


def distiller_prompt(records):
    fields = ("record_id", "error_category", "verdict_category", "tags", "mistake_summary",
              "approved_feedback", "outcome")
    lines = [json.dumps({name: record[name] for name in fields}, ensure_ascii=False) for record in records]
    return DISTILLER.format(records="\n".join(lines))


def parse_json(text, kind):
    """The first JSON object or list in a model reply, or None."""
    opener, closer = ("{", "}") if kind is dict else ("[", "]")
    start, end = text.find(opener), text.rfind(closer)
    if start < 0 or end <= start:
        return None
    try:
        value = json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return None
    return value if isinstance(value, kind) else None
