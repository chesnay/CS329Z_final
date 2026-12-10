"""The "Result of the last run" block (build plan W1c; DECISIONS P6, handover D4).

Built only from the verifier's structured result (W1b), never from raw output.
The same block goes to the student and the teacher, in every condition.

- Failure on a sample: the sample number, its input, what the program
  printed, the expected output (public in the statement), and, for a crash,
  the error output.
- Failure on a hidden test: the test number and failure kind only; for a
  runtime error, the exception type and line number. Never the input, the
  expected output, the program's output, or the error message.

Program output and error output are cut to ``MAX_LINES`` lines or
``MAX_CHARS`` characters, whichever is shorter.
"""

from __future__ import annotations

from typing import Any

MAX_LINES = 20
MAX_CHARS = 1000
_KIND_TEXT = {
    "wrong_answer": "wrong answer",
    "runtime_error": "runtime error",
    "timeout": "time limit exceeded",
}


def truncate(text: str | None) -> str:
    text = (text or "").rstrip("\n")
    lines = text.splitlines()
    cut = "\n".join(lines[:MAX_LINES])
    cut = cut[:MAX_CHARS]
    return cut + ("\n… (truncated)" if cut != text else "")


def render_evidence(result: dict[str, Any], problem: dict[str, Any]) -> str:
    """The evidence block for a failed run. A passing result has no evidence."""
    if result.get("passed"):
        raise ValueError("a passing run has no evidence block")
    failure = result.get("failure") or {}
    kind = failure.get("kind")
    if kind == "missing_program":
        return "No program was found at /app/solution.py."
    kind_text = _KIND_TEXT.get(kind, "failed")
    sample = failure.get("sample")
    if sample is None:
        detail = kind_text
        if kind == "runtime_error":
            where = failure.get("exception_type") or "error"
            if failure.get("line"):
                where += f" at line {failure['line']}"
            detail = f"{kind_text} ({where})"
        return f"Your program passed all samples but failed hidden test {failure.get('test')}: {detail}."

    example = (problem.get("examples") or [])[sample - 1]
    lines = [f"Sample {sample}: {kind_text}.", "Input:", (example.get("input") or "").rstrip("\n")]
    printed = truncate(failure.get("stdout"))
    if printed:
        lines += ["Your program printed:", printed]
    else:
        lines.append("Your program printed nothing.")
    if kind == "wrong_answer":
        lines += ["Expected:", (example.get("output") or "").rstrip("\n")]
    if kind == "runtime_error":
        error = truncate(failure.get("stderr"))
        if error:
            lines += ["Error output:", error]
    return "\n".join(lines)
