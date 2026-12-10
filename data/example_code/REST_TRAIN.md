# What we are doing

We want to know which small models can repair a wrong Python program when the problem statement is good enough for a strong coder to solve. A miss by a small model should mean the model failed, not that the statement or the tests are broken.

The student task is condition 01. The model sees the statement, the samples, and one Codeforces submission that was already rejected. The teacher line is `try again`. It must return the whole Python program. Harbor grades that program on the official tests after the model stops. Five attempts are five separate calls at temperature 0.7, not five rounds of test feedback. The models are Llama 3.2 1B Instruct, Ministral 3B, and Llama 3.2 3B.

Dev and test stay unread. Every problem in this note is from the train split.

## What is already done

The repair list is `data/splits/codeforces/repair200.jsonl`: 200 train problems, one failed starter each. A strong coder has solved 158 of them.

- 104 were solved by Qwen3-Coder 30B-A3B or Qwen2.5-Coder 32B on the stored statement.
- `697/B` was solved by Qwen3-Coder after a formula repair (`10^{B}`, `10^{100}`).
- 53 more were solved later by Qwen3-Coder, including four that passed only at temperature 0.4: `114/A`, `141/B`, `603/B`, and `904/B`.

The three small models then ran on 157 of those 158. `195/B` was left out because its instruction contains a hidden expected output. Each model had five attempts. A problem counts as solved when any attempt passes.

| Model | Problems solved | Passing trials | Average passing attempts when solved |
| --- | --- | --- | --- |
| Llama 3.2 1B | 8 of 157 | 9 of 785 | 1.1 of 5 |
| Ministral 3B | 63 of 157 | 166 of 785 | 2.6 of 5 |
| Llama 3.2 3B | 28 of 157 | 56 of 785 | 2.0 of 5 |

At least one small model solved 74 of the 157. All three solved `39/D`, `158/A`, and `409/H`. The run cost about $0.22. The record is `data/example_code/harbor_jobs/solved158_summary.json`.

The other Harbor job, `cond01__llama-3.2-1b__k5__t07`, was stopped earlier and is not resumed. Some of its trials saw statements from before the math repair.

## What we do next

`scripts/run_rest_train.py` continues on the train problems a strong coder has not passed. On 5 November 2026 that set is 262 problems:

- 221 usable train problems that are not in the repair list of 200
- 41 repair problems that are still unsolved, including six whose statements were restored after a bad automatic rewrite (`221/B`, `257/B`, `402/C`, `560/B`, `723/B`, `813/B`)

`44/H` is not in the 262. All six of its accepted programs crash on the first stored test, so a model cannot pass that grade. The script has been written and has not been started.

The run has three stages.

1. **Solve.** Qwen3-Coder (`qwen/qwen3-coder`) gets up to three tries at temperature 0.7. The calls stop at the first program that passes the official tests. The statement is not changed. The audit is `data/example_code/instruction_audit_rest_train.jsonl`.
2. **Clean the misses.** For a problem that fails all three tries, Qwen3-Coder sees one accepted program that already passes the stored tests and may insert math markup (`^`, `_`, `{`, `}`, `$`, and backslash). It then tries the repaired statement up to three times, without that program. The new text is saved only when a try passes. A reply that deletes words, spaces, or braces is discarded, and so is a reply that quotes the accepted program or a hidden output. The audit is `data/example_code/instruction_audit_rest_train_clean.jsonl`. `problems.parquet` changes only for a repair that passes.
3. **Small models.** Harbor runs the same three small models, five attempts each, temperature 0.7, only on the problems this run's smart coder solved. The starter is the repair-list submission when the problem is on that list. Otherwise it is one failed train submission, preferring a wrong answer that passed at least one test, then a runtime error, then a compilation error. Tasks go to `data/example_code/harbor_tasks/rest_train/train/`. Job names start with `rest_train`, so they do not resume `solved158` or the stopped `cond01` job. The summary is `data/example_code/harbor_jobs/rest_train_summary.json`. It includes, for each model, how many problems were solved and the average number of passing attempts among those solved problems.

A problem the smart coder never passes is not given to the small models.

## How to run it

From the Tagent01 root:

```bash
uv run python scripts/run_rest_train.py --list
uv run python scripts/run_rest_train.py --smart-only --workers 8
uv run python scripts/run_rest_train.py --clean-only --workers 8
uv run python scripts/run_rest_train.py --small-only
```

`--list` only prints the counts. The other commands call OpenRouter. `--workers 8` is the concurrency used for the coder calls. The small-model stage runs four Harbor trials at a time. Running the script with no stage flag runs all three stages in order.

## Where the other notes are

The dataset and the two inspection scripts are described in `data/example_code/LOGIC.md`. How a Harbor task is built is in `data/example_code/HARBOR.md`. The file list and the verdict codes are in `data/README.md`. The earlier testing memo is `docs/plans/SMALL_LLM_CODEFIX_TESTING_STRATEGY.md`.
