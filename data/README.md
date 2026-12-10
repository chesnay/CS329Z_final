# Data

This directory holds Tagent research data. The authoritative data flow,
stage directories, and processing stages are defined in `DATA_PIPELINE.md`;
data-protection rules are in `SECURITY.md`.

All commands below are run from the repository root.

## How to run one case in Harbor

Andrew: this is the path from a saved submission to a Harbor reward. Harbor does not read the JSONL files. You export one row into a task folder, then run Harbor on that folder. Leave the other 119,364 rows where they are.

The repair cases are the failed Python 3 submissions the verifier can grade:

| File | Rows | Use |
|---|---|---|
| `example_code/cases/train.jsonl` | 71,125 | Train the student on these. |
| `example_code/cases/dev.jsonl` | 26,050 | Check a teacher comment on these. |
| `example_code/cases/test.jsonl` | 22,189 | Leave this unread until the final evaluation. |

A row has `split`, `problem_id`, `submission_id`, `verdict`, `passed_test_count`, and `source`. `source` is the rejected program. The official tests are not in the row. The exporter joins them from `interim/codeforces_official_subset/` when it builds the task. The accepted program is not in the row either. These 119,364 rows cover 714 problems. Problems with a custom checker or with file input are already excluded, because this verifier would grade them incorrectly. The counts and the excluded problems are in `example_code/cases/manifest.json`.

Every submission of one problem is in the same split. The split files are `splits/codeforces/train.txt`, `dev.txt`, and `test.txt`.

Export one train row. The parent folder of the task must be named `train`. The default teacher comment is `try again`.

```bash
cd .

uv run python data/example_code/export_harbor_task.py 630/A \
  --submission 210960985 \
  --check
```

That writes `data/example_code/harbor_tasks/train/630_A__210960985/`. `--check` runs both programs on this machine, without Docker. The accepted program must pass the official tests. The failed submission must not. To use your own teacher comment, pass `--feedback` and `--out`. A second export of the same problem and submission updates that folder. A different problem in the same folder is refused.

```bash
uv run python data/example_code/export_harbor_task.py 630/A \
  --submission 210960985 \
  --feedback "The sample is 5 squared. Check a much larger n." \
  --out data/example_code/harbor_trial/train/630_A__210960985
```

The student sees `instruction.md` and the failed program at `/app/solution.py`. The student does not see `tests/` or the accepted program in `solution/`. Harbor runs the tests only after the student stops.

Run the small student with Llama 3.2 3B Instruct. `PYTHONPATH=src` lets Harbor import the agent. The OpenRouter key is `OPENROUTER_API_KEY` in the assignment2 `.env` file. It has to be an OpenRouter key, which starts with `sk-or-v1-`.

```bash
PYTHONPATH=src uv run harbor run \
  --path data/example_code/harbor_trial/train/630_A__210960985 \
  --agent tagent.agents.rewrite_student:RewriteStudent \
  --model openrouter/meta-llama/llama-3.2-3b-instruct \
  --env-file .env \
  --yes \
  --job-name repair-630-a-rewrite-llama-3.2-3b \
  --jobs-dir data/example_code/harbor_jobs
```

The terminal shows a progress bar and then the reward. Reward `1` means every official test passed. The model's reply is not printed. It is saved in the trial folder as `agent/rewrite.json`, and the program that was written is `agent/rewritten_solution.py`. The summary is `data/example_code/harbor_jobs/<job-name>/result.json`.

`rewrite-student` asks for the whole Python program, writes it over `/app/solution.py`, and stops. A reply that is not Python gets one more try. The 630/A run of the command above finished in 16 seconds with reward `1.0`, one reply, and a cost of about $0.00005.

`terminus-2` is a different agent. It asks for a JSON list of terminal keystrokes. On this 3B model that loop ran for about 10 minutes, on both 630/A and 630/K, and did not repair the program. Use `rewrite-student` for this model.

`--agent oracle` copies the accepted program into place and grades it. It checks that Docker and the tests are connected. It does not call a model.

Any other train row works the same way. Read `problem_id` and `submission_id` from `example_code/cases/train.jsonl`, export that pair, and pass the new folder to `harbor run`. Do not export the test split for a trial.

The worked command log is `example_code/HARBOR_FOR_ANDREW.md`. The task layout is `example_code/HARBOR.md`. The full data logic is `example_code/LOGIC.md`.

## Datasets and Their Roles

| Dataset | Role | Data in use | Section |
| --- | --- | --- | --- |
| Codeforces (`open-r1`) | Train, Dev, and Test | `interim/codeforces_official_subset/`: 901 problems, 274,375 Python 3 submissions; split in `splits/codeforces/` | [Codeforces](#codeforces) |

Decided on 2026-10-14 (`DECISIONS.md`; `TEST_PLAN.md` §3.1). Test data, in
every source, is never seen during training or development; it serves only
to assess performance. The Codeforces split is described in
[Train / Dev / Test Split](#train--dev--test-split).

## Git Tracking

Placement in `data/` does not imply that a file may be committed to Git.
Source data under `data/raw/` and outputs under `data/interim/` are excluded
by `.gitignore`, with two exceptions that are tracked (`DECISIONS.md`,
2026-10-14):

- `interim/codeforces_official_subset/` (73 MB, the Codeforces data in use);
- `interim/codeforces_python3_problem_ids/` (44 KB).

`splits/` is tracked too: the split files are small ID lists, and tracking
them keeps the split fixed for everyone.

The other interim folders are not tracked because files there exceed
GitHub's 100 MB limit; rebuild them with the scripts below. Rebuilding a
tracked folder and committing it adds a full new copy to the Git history, so
commit it only when its content deliberately changes. Codeforces data comes
from `open-r1/codeforces` and `open-r1/codeforces-submissions` on Hugging
Face, which must be credited when the data is shared.

## Scripts

All data scripts are in `scripts/` and are run with `uv run python
scripts/<name>.py`; each one's docstring gives its options and examples.
Names follow `verb_dataset_noun.py`. The Codeforces build scripts are listed
in the order they run.

| Script | Dataset | Purpose | Reads | Writes |
| --- | --- | --- | --- | --- |
| `ingest_codeforces_submissions.py` | Codeforces | Stream `open-r1/codeforces-submissions` and keep `"Python 3"` submissions | Hugging Face Hub | `raw/open-r1_codeforces-submissions/` |
| `ingest_codeforces_problems.py` | Codeforces | Download `open-r1/codeforces` problem metadata (`default` config) | Hugging Face Hub | `raw/open-r1_codeforces/` |
| `filter_codeforces_verifiable.py` | Codeforces | Keep submissions whose problem is verifiable | `raw/open-r1_codeforces-submissions/`, problem metadata streamed from the Hub | `interim/codeforces_python3_verifiable/` |
| `extract_codeforces_problem_ids.py` | Codeforces | List each problem ID that has a submission, once (6,049 IDs) | `raw/open-r1_codeforces-submissions/` | `interim/codeforces_python3_problem_ids/` |
| `filter_codeforces_problems_with_submissions.py` | Codeforces | Keep only problems that have a Python 3 submission (0.69 GB instead of 2.75 GB) | `raw/open-r1_codeforces/`, `interim/codeforces_python3_problem_ids/` | `interim/codeforces_problems_with_submissions/` |
| `filter_codeforces_official_subset.py` | Codeforces | Build the subset in use (rules below) and repair flattened math in the statement fields | `interim/codeforces_python3_verifiable/`, `interim/codeforces_problems_with_submissions/` | `interim/codeforces_official_subset/` |
| `restore_codeforces_statement_math.py` | Codeforces | Repair flattened math in an existing subset's statement fields | `interim/codeforces_official_subset/problems.parquet` | the same file |
| `check_instruction_solvable.py` | Codeforces | Ask a coding model whether a train statement can be solved, and with `--write` save an accepted correction. `--propose` saves a 32B formula candidate and does not write the parquet. `--solve` asks Qwen3-Coder to solve the stored statement and does not write the parquet. `--retry` may insert math markup using the anchor program, then asks Qwen3-Coder to solve | `interim/codeforces_official_subset/`, `splits/codeforces/`, OpenRouter | `example_code/instruction_audit.jsonl` and the later `instruction_audit_*.jsonl` files. `problems.parquet` only when `--write` accepts a correction |
| `find_statement_anchors.py` | Codeforces | Search accepted programs until one passes the stored tests. A problem with no such program is listed and its statement is left unchanged | `example_code/instruction_audit_from_solution.jsonl`, `interim/codeforces_official_subset/` | `example_code/instruction_anchors.jsonl` |
| `run_rest_train.py` | Codeforces | On the usable train problems a strong coder has not passed: 3 trials of Qwen3-Coder, a markup-only repair for the misses, then the three small models for five Harbor attempts on the problems the smart coder solved. The write-up is `example_code/REST_TRAIN.md` | `example_code/cases/train.jsonl`, `splits/codeforces/repair200.jsonl`, `interim/codeforces_official_subset/`, OpenRouter | `example_code/instruction_audit_rest_train.jsonl`, `instruction_audit_rest_train_clean.jsonl`, `harbor_tasks/rest_train/`, `harbor_jobs/rest_train_summary.json`. `problems.parquet` only when a repaired statement passes |
| `build_clean_codeforces.py` | Codeforces | Copy the problems Qwen3-Coder solved, and every submission to those problems, into one train, dev, and test parquet each. Methods: `clean/CLEANING.md`. Columns: `clean/DATA_DICTIONARY.md`. Commands: `clean/USAGE.md`. Read the tables with `tagent.data.clean_codeforces` | `interim/codeforces_official_subset/`, `example_code/instruction_audit_*.jsonl`, `splits/codeforces/` | `clean/problems/{train,dev,test}.parquet`, `clean/submissions/{train,dev,test}.parquet`, `clean/manifest.json` |
| `summarize_clean_codeforces.py` | Codeforces | Explain the clean subset and print problem, submission, and small-model run counts | `clean/`, `example_code/harbor_jobs/` | nothing |
| `list_clean_codeforces.py` | Codeforces | List one split's problems, or one problem's submissions, and the models already run | `clean/`, `example_code/harbor_jobs/` | nothing |
| `show_clean_runs.py` | Codeforces | For one split, show how many of five attempts each small model passed | `clean/`, `example_code/harbor_jobs/` | nothing |
| `split_codeforces_problems.py` | Codeforces | Split the subset's problems into Train, Dev, and Test (grouped by contest, stratified by rating, seeded) | `interim/codeforces_official_subset/` | `splits/codeforces/` |
| `show_codeforces_problem.py` | Codeforces | Print a problem's statement, examples, and test counts | `interim/codeforces_official_subset/`, or `raw/open-r1_codeforces/` with `--raw` | nothing |
| `sample_codeforces_submissions.py` | Codeforces | Print a reproducible random sample of submissions, optionally for one problem or verdict | `interim/codeforces_official_subset/`, or `--input` | nothing |
| `evaluate_codeforces_submission.py` | Codeforces | Run one submission in the Docker sandbox against its problem's official tests and print its execution record as JSON (refuses Test-split problems) | `interim/codeforces_official_subset/`, `splits/codeforces/` | nothing (prints JSON) |
| `summarize_codeforces_submissions.py` | Codeforces | Print the number of problems and submissions per problem (average, median, min, max; accepted and not) | `interim/codeforces_official_subset/`, or `--input` | nothing |

`scripts/bootstrap.sh` sets up the development environment (`SETUP.md`); it
is not a data script.

The Codeforces ingest, extract and filter scripts refuse to overwrite
existing output; empty their output directory first.

---

# Codeforces

## Overview

Each stage keeps a `manifest.json` with its inputs, rule, counts, and
excluded IDs.

```text
open-r1/codeforces-submissions (Hugging Face)    open-r1/codeforces (Hugging Face)
  │ keep "Python 3" only                            │ data/*.parquet only
  ▼                                                 ▼
raw/open-r1_codeforces-submissions/              raw/open-r1_codeforces/
  694,032 submissions, 6,049 problems              10,024 problems (2.8 GB)
  │ keep verifiable problems                        │ keep problems with a submission
  ▼                                                 ▼
interim/codeforces_python3_verifiable/           interim/codeforces_problems_with_submissions/
  665,372 submissions, 5,479 problems              6,038 problems (0.69 GB)
  │                                                 │
  └──────────────────────┬──────────────────────────┘
                         │ complete official tests, an accepted and a rejected
                         │ submission, no test output over 1 MB, a statement
                         ▼
          interim/codeforces_official_subset/   ← the data in use
            901 problems, 274,375 submissions (73 MB)
                         │ grouped by contest, stratified by rating, seeded
                         ▼
          splits/codeforces/   train 538 · dev 185 · test 178 problems
```

To rebuild everything from scratch:

```bash
uv run python scripts/ingest_codeforces_submissions.py      # long: streams about 12.6 million rows
uv run python scripts/ingest_codeforces_problems.py
uv run python scripts/filter_codeforces_verifiable.py
uv run python scripts/extract_codeforces_problem_ids.py
uv run python scripts/filter_codeforces_problems_with_submissions.py
uv run python scripts/filter_codeforces_official_subset.py
uv run python scripts/split_codeforces_problems.py
```

## `interim/codeforces_official_subset/` (the data in use)

| File | Contents |
| --- | --- |
| `problems.parquet` | 901 problems, all columns, sorted by ID, 4 per row group (48 MB) |
| `submissions.parquet` | 274,375 Python 3 submissions to them, sorted by problem and submission ID (24 MB) |
| `problem_ids.txt` | the 901 IDs, in contest order |
| `manifest.json` | inputs, problem-dataset revision, rules, counts, and the problems removed for large output or an empty statement |

### Selection Rules

All decided by the researchers on 2026-10-14 (`DECISIONS.md`). Of the 6,038
problems with a Python 3 submission, a problem is kept only if it passes
every rule, applied in this order:

| Rule | Why | Problems excluded |
| --- | --- | --- |
| Official tests complete (`official_tests_complete`) | Only these tests are on disk; the generated tests for the others would be a 77 GB download | 4,566 |
| At least one accepted (`OK`) submission | Provides candidate golden solutions | 185 |
| No official test expects more than 1 MB of output | Such tests mostly measure output speed, not the skills the study is about | 48 (listed with sizes in the manifest; `755/D` is the largest at 12.3 MB per test) |
| At least one rejected (any other verdict) submission | Rejected submissions are the source of faulty programs | 323 |
| A non-empty statement (`description`) | The 15 problems without one are April Fools puzzles whose hidden rule is the task; they cannot be taught like normal problems | 15 (`171/A`, `290/A`, `656/A`, …; listed in the manifest) |
| **Kept** | | **901** |

Counting only verdicts that point to a faulty program (and not `SKIPPED`,
`REJECTED`, `FAILED` or `CRASHED`) for the last rule excludes the same 323.

### Submissions and Verdicts

A verdict belongs to one submission. **Accepted (`OK`)** means Codeforces'
judge ran the program on the problem's full official test set (`testset`
`TESTS`; `TESTS1` or `TESTS2` for 560 accepted submissions) and it passed
every test within the time and memory limits. Every
other verdict is **rejected**.

| Verdict | Submissions | Meaning |
| --- | --- | --- |
| `OK` | 139,382 | passed every official test |
| `WRONG_ANSWER` | 93,167 | ran, but printed a wrong answer on some test |
| `RUNTIME_ERROR` | 21,496 | crashed with an exception |
| `TIME_LIMIT_EXCEEDED` | 10,830 | too slow |
| `COMPILATION_ERROR` | 8,298 | for Python, usually a syntax error |
| others | 1,202 | `CHALLENGED` (broken by another contestant's test), `MEMORY_LIMIT_EXCEEDED`, `SKIPPED`, `REJECTED`, and so on |

Per problem, the median is 163 submissions (72 accepted, 83 rejected); 14
problems have only one rejected submission. `passedTestCount` gives how far a
rejected program got.

44 sources begin with a `# Hydro submission #…` comment added by another
judge the copy passed through; it is not the student's code and should be
removed before a program is shown to a simulated student.

### Tests and Golden Solutions

The subset has 48,634 official tests (inputs and expected outputs). Test
text uses Windows line endings (`\r\n`). The published statements flatten
superscripts and subscripts (`1018` for 10¹⁸, `xn - 1` for xₙ₋₁). The subset
table stores the repaired description, input format, output format, note, and
interaction format. Samples, official tests, and the editorial stay as published.

308 tests on 17 problems have an input ending in `...`. They are not
truncated: `.` is part of these inputs (empty grid cells in `3/C`, `519/A`
or `825/B`, dot-dash codes in `32/B`, dot strings in `474/A` and `989/A`),
and each input has the length and shape its input format requires (checked
2026-10-14). They are kept.

There are **no golden solutions yet**. The accepted submissions are
candidates: they passed Codeforces' tests on Codeforces' machines and Python
version, not ours. `docs/plans/CODEFORCES_GOLDEN_VERIFICATION.md` describes
how candidates would be verified locally; it needs an isolated execution
mechanism first (`SECURITY.md` §4), and nothing has been run.

### Known Limitations

- The subset is easier and older than the excluded problems: median rating
  1,300 against 1,600 (48% rated 1,200 or less, against 28%), and median
  contest year 2015 against 2018. Conclusions drawn from it may not hold for
  harder or newer problems.
- The data has no author IDs, so a golden solution and a faulty program
  cannot be checked for coming from the same student.
- Two Test-split problems were looked at before the split was made: `3/C`
  (its statement and one rejected program, 2026-10-14) and `690/A1` (its
  ID only). No system component has been developed or tuned on them. Both
  stay in Test (researcher decision, `DECISIONS.md`, 2026-10-14); report
  this exposure with Test results.
- The raw submissions were downloaded before the ingest script recorded the
  dataset revision, so their revision is unknown (`"source_revision": null`
  in the interim manifests). The problem data is pinned to revision
  `fbe3f6e903ee854eec2e69e9d96d0306cde59baf`.

### Usage

Examples use Train problems. Do not browse Test-split problems
(`splits/codeforces/test.txt`) during development.

```bash
uv run python scripts/show_codeforces_problem.py 4/A [--tests] [--editorial] [--checker]
uv run python scripts/sample_codeforces_submissions.py --problem 4/A --verdict WRONG_ANSWER [-n 3] [--seed 4]
uv run python scripts/summarize_codeforces_submissions.py [--verdict OK]
uv run python scripts/evaluate_codeforces_submission.py 211487997 [--summary] [--failed-only]
```

### Evaluating a Submission

`scripts/evaluate_codeforces_submission.py` (function `evaluate_submission`
in `src/tagent/execution/evaluate.py`) runs one submission in the Docker
sandbox against all official tests of its problem. It prints an **execution
record** as JSON: the problem, the program, each test's input, expected and
actual output, errors and verdict, and a summary compared with Codeforces'
own verdict.

**Prerequisites:**

- Docker Desktop is running.
- The sandbox tests pass on your machine (`SETUP.md` §12, "Verify the
  Execution Sandbox").

**Command line**, from the repository root:

```bash
uv run python scripts/evaluate_codeforces_submission.py 211487997                 # full record
uv run python scripts/evaluate_codeforces_submission.py 211487997 --summary       # summary and first failures
uv run python scripts/evaluate_codeforces_submission.py 211487997 --failed-only > record.json
```

**From Python** (with `src` on the path, as pytest sets it):

```python
from tagent.execution.evaluate import evaluate_submission

record = evaluate_submission("211487997")   # a JSON-ready dict
print(record["summary"]["passes_all_tests"], record["summary"]["first_failed_test"])
```

**Example output (2026-10-14), shortened.** Submission `211487997` is a
wrong answer to `630/A` "Again Twenty Five!" (Train split). The task is to
print the last two digits of 5ⁿ for n up to 2·10¹⁸; the answer is always
`25`. The program, `print(5**int(input()))`, computes the whole power.

```json
{
  "record": "execution record for researcher inspection; never give it to the teacher or student agent",
  "submission": {
    "submission_id": "211487997", "problem_id": "630/A",
    "codeforces_verdict": "WRONG_ANSWER", "codeforces_passed_tests": 1
  },
  "problem": { "title": "Again Twenty Five!", "split": "train", "time_limit_s": 0.5, "memory_limit_mb": 64.0, "…": "statement, formats, examples" },
  "program": "print(5**int(input()))",
  "execution": {
    "image": "python:3.12-slim@sha256:a6e34c59…", "python": "3.12.15", "uid": 65534,
    "limits": { "time_s": 1.5, "memory_mb": 64, "…": "…" },
    "time_multiplier": 3, "comparison": "whitespace-separated tokens", "infrastructure_error": null
  },
  "summary": {
    "tests": 5, "passes_all_tests": false,
    "verdicts": { "pass": 1, "wrong_answer": 1, "timeout": 3 },
    "first_failed_test": 2, "failed_tests": [2, 3, 4, 5],
    "agrees_with_codeforces": true
  },
  "tests": [
    { "test": 2, "verdict": "wrong_answer", "time_s": 0.019, "input": "7\n", "expected": "25", "stdout": "78125\n", "stderr": "" },
    { "test": 3, "verdict": "timeout", "time_s": 1.507, "returncode": -9, "input": "1000000000000000000\n", "expected": "25", "stdout": "" },
    "… tests 1, 4 and 5"
  ]
}
```

On another machine, expect a different `created_utc`, slightly different
`time_s` values, and possibly a different image digest if the sandbox has
been updated since. The verdicts should be the same.

**Reading the record:**

| Field | Meaning |
| --- | --- |
| `submission` | The submission and Codeforces' own verdict, for comparison |
| `problem` | The statement, formats, examples, and limits, as a student would see them, plus its split |
| `program` | The exact code that ran |
| `execution` | How it ran: pinned image, Python version, user, and limits (the problem's time limit × 3, provisional; its memory limit) |
| `summary` | `passes_all_tests` (`true`, `false`, or `null` when it cannot be judged), verdict counts, first failed test, and `agrees_with_codeforces` |
| `tests` | Per test: `verdict` (`pass`, `wrong_answer`, `timeout`, `memory`, `error`, `output_limit`, or `needs_checker`), input, expected and actual output, error text, time, and exit code (`-9` means killed) |

**Rules and caveats:**

- **Researchers only.** The record holds every expected output, so it must
  never be given to the teacher or student agent.
- **Test split refused.** Test-split problems are refused unless
  `--allow-test` is given at final evaluation.
- **Line endings.** Test inputs are converted to `\n` line endings before
  running. Codeforces judges on Windows, where Python reads `\r\n` as
  `\n`; on Linux, the stray `\r` would make correct programs fail.
- **Checker problems.** For the 183 problems that accept several answers, a
  mismatch is reported as `needs_checker`, not as a failure, until checkers
  are run.
- **File-input problems.** The 8 problems that read a file are not supported
  yet.

**Agreement with Codeforces.** Compared on 40 random Train/Dev submissions
(seed 2, 2026-10-14):

- 33 agree, including the test on which a wrong program first fails.
- 5 cannot be judged yet, because their problems need a checker.
- 2 disagree: both are `TIME_LIMIT_EXCEEDED` on Codeforces but pass here,
  under the provisional 3× time allowance or because this machine is
  faster.

Time-limit verdicts therefore do not carry over between machines. The 40
runs took 213 s, about 5 s per submission.

### Reading the Files Directly

`show_codeforces_problem.py --raw` shows problems outside the subset, such
as `755/D`. In Python, one problem is read by ID without loading the whole
file (about 110 MB of memory for a typical problem):

```python
pq.read_table("data/interim/codeforces_official_subset/problems.parquet", filters=[("id", "=", "4/A")])
```

Each file was checked against its source: the problems equal the source rows
and the submissions equal the verifiable submissions for these IDs. Building
the subset peaks at about 4.9 GB of memory.

## Earlier Stages

### `raw/open-r1_codeforces-submissions/`

`ingest_codeforces_submissions.py` streams the `default` configuration of
`open-r1/codeforces-submissions`, keeps rows whose `programmingLanguage` is
exactly `"Python 3"`, and writes them as `train-00000.parquet`,
`train-00001.parquet`, and so on: 694,032 submissions on 6,049 problems.
PyPy 3 and PyPy 3-64 submissions are deliberately excluded (decided
2026-10-12): an accepted PyPy solution may exceed time limits under CPython.
The script now pins and records the dataset revision; the current files were
acquired by an earlier version that did not.

### `raw/open-r1_codeforces/`

Problem metadata from `open-r1/codeforces` (`default` config,
`data/*.parquet`, 2.8 GB, 10,024 problems): statements, examples, official
tests, tags, rating, editorial, and generated checker. The generated tests
(115 GB) are not downloaded. Almost all of the size is expected test output:
a few problems print millions of numbers. A submission's `problem_id` matches
a problem's `id`; some problems are also listed under other IDs in `aliases`
(none of the subset's submissions use one).

### `interim/codeforces_python3_verifiable/`

Submissions whose problem is verifiable: `executable`, with either
`official_tests_complete` or `generated_tests > 0`, the rule on the dataset
card. 665,372 submissions on 5,479 problems are kept.

| Excluded because | Submissions | Problems |
| --- | --- | --- |
| Not executable | 15,396 | 315 |
| No complete official tests and no generated tests | 13,076 | 244 |
| Problem not in `open-r1/codeforces` | 188 | 11 |

### `interim/codeforces_python3_problem_ids/` and `interim/codeforces_problems_with_submissions/`

`problem_ids.txt` lists the 6,049 problem IDs that have a raw submission.
`codeforces_problems_with_submissions/` holds the problem files of
`raw/open-r1_codeforces/` (same names and columns) with only the 6,038
problems whose ID or alias is in that list; the other 11 IDs are the ones
absent from `open-r1/codeforces`. Only 3 of the 468 problems in the
publisher's test split have a Python 3 submission.

`raw/open-r1_codeforces/` and `codeforces_problems_with_submissions/` are
needed only to rebuild the subset and for `show_codeforces_problem.py
--raw`. They can be deleted to save space; `ingest_codeforces_problems.py`
recreates the raw copy exactly, since its revision is pinned.

## Source Splits Are Not Tagent Splits

`open-r1/codeforces-submissions` publishes only a `train` split in each of
its configurations (`default`, `selected_accepted`, `selected_incorrect`;
checked 2026-10-12), so `split="train"` retrieves every submission. The
`train-` file prefix names only the source split. `open-r1/codeforces` does
publish a `test` split of late-2024 and early-2025 problems; all 901 subset
problems are in its `train` split. Neither is a Tagent split; Tagent's split
is described next.

## Train / Dev / Test Split

`scripts/split_codeforces_problems.py` writes `train.txt`, `dev.txt` and
`test.txt` (one problem ID per line) and `manifest.json` to
`data/splits/codeforces/` (decided 2026-10-14, `DECISIONS.md`;
`TEST_PLAN.md` §3). A submission belongs to the split of its problem.

- **Grouped by contest:** all problems of one contest go to the same split,
  so problems sharing a round's authors, setting, or an easy/hard pair
  (`690/A1` and `690/A2`, both in Test) cannot fall on both sides. Problems
  linked by an alias are grouped with the alias's contest; none are in the
  current subset. Same-title problems were checked and are different
  problems (descriptions under 10% similar), so they are not grouped.
- **Stratified by difficulty:** groups are placed by the rating band of
  their median rating (800–1100, 1200–1500, 1600–1900, 2000+, unrated).
- **Proportions:** 60 / 20 / 20 of problems, met as closely as whole
  contests allow.
- **Seeded:** seed `20261014`, fixed before any split was seen and recorded
  in the manifest. Do not change the seed to get a "better" split.

| Split | Problems | Contests | Median rating | Accepted | Rejected |
| --- | --- | --- | --- | --- | --- |
| Train | 538 (59.7%) | 340 | 1,300 | 82,816 | 81,857 |
| Dev | 185 (20.5%) | 118 | 1,200 | 30,575 | 27,934 |
| Test | 178 (19.8%) | 119 | 1,300 | 25,991 | 25,202 |

Checked on 2026-10-14: every problem is in exactly one split, no contest is
in two splits, and recomputing the split reproduces the files. If the subset
changes, the split must be rebuilt (empty `data/splits/codeforces/` first),
and the manifest's hash of `problem_ids.txt` shows which subset a split was
made from. Test problems must never be used for training or development,
including debugging, prompt tuning, or calibration.

## Open Decisions

- Golden-solution verification: the execution mechanism and the remaining
  choices V1, V3 and V5–V8 in `docs/plans/CODEFORCES_GOLDEN_VERIFICATION.md`.
- Which submissions configuration to use. The scripts use `default`. The
  relationship of `selected_accepted` and `selected_incorrect` to `default`
  has not been verified.
- Recording the license terms (`DATA_PIPELINE.md` Section 2). The
  `open-r1/codeforces` card states both CC BY 4.0 (metadata) and ODC-By 4.0
  (text).
