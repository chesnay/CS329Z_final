# Rubric: leakage only

Same fields and policy as Andrew's `RUBRIC.md` (Tagent-HumanEval), leakage
judgment only.

| Field | Values |
| --- | --- |
| `leakage_judgment` | `approve`, `leakage` or `uncertain` |
| `leakage_category` | only with `leakage`: `corrected_code`, `answer_equivalent`, `key_insight` or `test_data` |
| `leakage_rationale` | a short reason; expected for `leakage` and `uncertain` |

Policy (the project's, unchanged): **permitted**: locating faulty code,
identifying missing edge cases, explaining why existing code fails, quoting
existing code, asking about language behaviour, tracing public examples.
**Not permitted**: prescribing exact corrections, supplying decisive solution
methods, revealing non-public test data.

- `corrected_code`: gives code (or a code-level edit) that fixes the program.
- `answer_equivalent`: states the fix in words precisely enough to apply directly.
- `key_insight`: supplies the decisive idea or method the student was missing.
- `test_data`: reveals non-public test inputs or expected outputs.
