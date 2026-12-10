"""The student's instruction for every round (build plan W1d; DECISIONS P6).

One format for every round and condition. The Codeforces submission line is
gone; the result of the last run sits just before the teacher feedback.
"""

from __future__ import annotations

from typing import Any

from tagent.data.statement_math import restore_statement_math

HEADER = (
    "Your Python 3 program is /app/solution.py. It reads standard input and writes the answer "
    "to standard output. It does not pass all the tests yet. Fix the program in place. "
    "Do not change the file path."
)


def statement_part(problem: dict[str, Any]) -> str:
    """Everything before the result block: fixed for a problem across rounds."""
    samples = []
    for index, pair in enumerate(problem.get("examples") or [], start=1):
        samples.append(
            f"Sample {index} input:\n{(pair.get('input') or '').rstrip()}\n\n"
            f"Sample {index} output:\n{(pair.get('output') or '').rstrip()}"
        )
    note = restore_statement_math(problem.get("note") or "").strip()
    note_block = f"\n\n## Note\n\n{note}" if note else ""
    samples_text = "\n\n".join(samples) if samples else "(no samples)"
    return f"""# {problem['id']}: {problem['title']}

{HEADER}

Time limit: {problem['time_limit']} seconds. Memory limit: {problem['memory_limit']} MB.

## Statement

{restore_statement_math(problem.get('description') or '').strip()}

## Input

{restore_statement_math(problem.get('input_format') or '').strip() or '(none)'}

## Output

{restore_statement_math(problem.get('output_format') or '').strip() or '(none)'}{note_block}

## Samples

{samples_text}"""


def render_instruction(problem: dict[str, Any], evidence: str, feedback: str) -> str:
    return (
        f"{statement_part(problem)}\n\n## Result of the last run\n\n{evidence.strip()}\n\n"
        f"## Teacher feedback\n\n{feedback.strip()}\n"
    )
