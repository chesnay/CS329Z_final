# Logic of the repair dataset

This file explains the data and the code in `data/example_code/`. The goal is a dataset of synthetic students: each student starts with a program Codeforces already rejected and the problem statement, then tries to fix that program. A teacher can later comment on the program. The student must not be handed the accepted solution or the hidden test outputs.

Two scripts implement that goal.

- `show_example.py` reads one problem and prints the statement, the submissions, the tests, and one accepted program.
- `export_harbor_task.py` checks the split, writes every usable failed submission into a train, dev, or test file, and can turn one of those submissions into a Harbor task directory.

## 1. What is stored

The official subset is `data/interim/codeforces_official_subset/`. It has 901 problems and 274,375 Python 3 submissions.

A problem row holds the statement, the input and output format, the samples, the official judge tests, the time and memory limits, and sometimes an editorial. A sample and an official test have the same shape, `{input, output}`, but they are not the same thing. The samples are the examples printed in the statement. The official tests are the judge's inputs and expected outputs.

A submission row holds one program in `source`, a `verdict`, and the `problem_id` it belongs to. The saved text is the program that was submitted. It is not the text that program printed, and it is not an error message from the judge.

There is no column named golden solution. The working solution used for scoring is the shortest submission whose verdict is `OK`. If two accepted programs have the same length, the smaller submission number is used. For `630/K` that program is submission `16156177`.

A failed submission is any row whose verdict is not `OK`. That includes `WRONG_ANSWER`, `RUNTIME_ERROR`, `TIME_LIMIT_EXCEEDED`, `COMPILATION_ERROR`, `MEMORY_LIMIT_EXCEEDED`, and the rarer non-OK verdicts. The dataset keeps all of them so that no failed attempt on a usable problem is dropped for its verdict.

## 2. The experiment

The first Harbor export started from an empty `/app/solution.py` and asked an agent to solve the problem from the statement alone. That is a solving task. It is not the task this dataset is for.

A synthetic student already has a program. The starting state is the pair

- the problem statement, including the samples, and
- one failed submission, copied unchanged into `/app/solution.py`.

The job is to repair that program. The instruction always ends with a teacher comment. The default comment is `try again`. Pass `--feedback` to replace that comment with your own text. The exporter does not invent a substantive hint, and it refuses to write an instruction that already contains the accepted program or the expected output of a hidden test.

The accepted program and the official tests still exist, because something has to decide whether the repair worked. They are the answer key. Harbor shows the student `instruction.md` and the files in `environment/`. It runs `tests/` only after the student is finished, and it uses `solution/` only for the oracle that demonstrates the tests are solvable. The student does not receive those directories.

`630/K` shows why the accepted program stays hidden. Submission `217126120` is a wrong answer because it divides with `/`, so the arithmetic is floating point. The accepted program divides with `//`. Showing the student that wrong program is the point: it is their code. Showing them the accepted program would hand them the repair.

## 3. Split by problem

Submissions are not assigned to train, dev, or test one by one. The split files list problem ids:

- `data/splits/codeforces/train.txt` has 538 problems
- `data/splits/codeforces/dev.txt` has 185 problems
- `data/splits/codeforces/test.txt` has 178 problems

A submission inherits the split of its `problem_id`. If `630/K` is in train, all 37 of its submissions are train: the 32 accepted programs and the 5 wrong answers. None of them is available as a dev or test case. That is the leakage rule. A model that has seen any submission, any test, or the accepted program for a problem during training must not be evaluated on another submission of that same problem.

`check_problem_split` checks three facts before any cases are written:

- no problem id appears in more than one split file
- every problem in the official subset appears in exactly one split file
- no split file names a problem that is not in the official subset

The split is also stronger than one problem at a time. It was built by contest: problems that share a contest, including contests named in a problem's aliases, stay in the same split. Contest 630 is therefore entirely in train. A model cannot study `630/K` and then be tested on another problem from contest 630.

When a Harbor directory is written, it is placed under a folder named for that split, for example `harbor_tasks/train/`. The exporter refuses to write a train problem into a directory named `dev` or `test`.

```bash
uv run python data/example_code/export_harbor_task.py --check-split
```

## 4. Which failed submissions become cases

`--all-failed` reads every submission in the official subset and writes one JSON line per failed submission on a usable problem.

```bash
uv run python data/example_code/export_harbor_task.py --all-failed
```

A problem is usable when all of these hold:

- `input_mode` is `stdio`, so the program reads standard input and writes standard output
- it is not interactive
- it has no custom checker, because the verifier compares tokens and a custom checker would disagree
- its official tests are marked complete
- at least one submission has verdict `OK`, so a repair can be scored

Of the 901 problems, 714 are usable: 421 train, 150 dev, and 143 test. The other 187 are skipped: 179 have a custom checker, and 8 read files instead of standard input. No problem was skipped for lack of an accepted submission.

The failed submissions on the skipped problems are not cases. There are 15,629 of them. Every other failed submission is a case. There are 119,364 cases:

| File | Cases | Problems |
|---|---|---|
| `data/example_code/cases/train.jsonl` | 71,125 | 421 |
| `data/example_code/cases/dev.jsonl` | 26,050 | 150 |
| `data/example_code/cases/test.jsonl` | 22,189 | 143 |

The counts by verdict are in `data/example_code/cases/manifest.json`. On train, the largest groups are 48,580 wrong answers, 11,711 runtime errors, 5,735 time limits, and 4,524 compilation errors.

Each line has six fields:

| Field | Meaning |
|---|---|
| `split` | `train`, `dev`, or `test`, copied from the problem |
| `problem_id` | for example `630/K` |
| `submission_id` | the Codeforces submission number |
| `verdict` | the non-OK Codeforces verdict |
| `passed_test_count` | how many judge tests passed before the failure |
| `source` | the failed program |

The official tests are not copied onto the line. They belong to the problem. Copying them once per student would repeat the same answer key tens of thousands of times and would place that key in the file a training script reads. The accepted program is not on the line either. Load the tests and the accepted program from `problems.parquet` and `submissions.parquet` only when scoring, and only for the split you are allowed to score.

Train on `train.jsonl`. Use `dev.jsonl` to check a teacher or a repair method. Leave `test.jsonl` unread until the final evaluation.

After writing the three files, the builder checks that no problem id landed in two of them. A failure there would mean a submission had leaked across splits.

## 5. One case as a Harbor task

The JSONL file is the dataset. A Harbor directory is one case, materialized so Harbor can run it. This command writes `data/example_code/harbor_tasks/train/630_K__217126120/`:

```bash
uv run python data/example_code/export_harbor_task.py 630/K --submission 217126120 --check
```

`--check` runs two programs against the official tests on this machine, without Docker and without a Harbor agent. The accepted program must pass every test. The student's program must fail at least one. Both are true for this example.

| Path | Who sees it | What it contains |
|---|---|---|
| `instruction.md` | the student | the statement, the samples, the submission number, the verdict, how many tests passed, and a teacher comment (`try again` unless `--feedback` replaces it) |
| `environment/solution.py` | the student, as `/app/solution.py` | the failed program, copied unchanged |
| `environment/Dockerfile` | Harbor, while building the image | Python 3.12 and that same starter file |
| `tests/official_tests.json` | the verifier, after the student finishes | every official input and expected output |
| `tests/test_outputs.py` | the verifier | runs `/app/solution.py` on each test |
| `tests/test.sh` | the verifier | writes `1` or `0` to `/logs/verifier/reward.txt` |
| `solution/solution.py` | the oracle only | the shortest accepted program |
| `solution/solve.sh` | the oracle only | copies that program over `/app/solution.py` |
| `task.toml` | Harbor | problem id, submission id, verdict, and split |

The verifier compares tokens split on whitespace, the same rule as `tagent.execution.sandbox.tokens_match`. A test fails if the program exits non-zero, exceeds three times the problem's time limit, or prints different tokens from the expected output. The reward is `1` only when every official test passes.

The instruction may quote a sample output, because the sample is part of the statement. It must not contain the expected output of a hidden test as its own line, and it must not contain the accepted program. `630/K` has a hidden test whose expected output is the single digit `1`. That digit also appears inside numbers in the statement, so the leak check looks for a whole line, not for a digit inside another number.

## 6. Looking at one problem

`show_example.py` is the inspection tool. It does not write the dataset.

```bash
uv run python data/example_code/show_example.py --help
uv run python data/example_code/show_example.py 630/K
uv run python data/example_code/show_example.py 630/K --incorrect
uv run python data/example_code/show_example.py 630/K --submission 217126120
```

The full report prints the statement, every submission's number and verdict, the incorrect submissions again, the official tests, the shortest accepted program, and the editorial when one is stored. `--incorrect` prints only the failed rows. `--submission` prints one program. If that program was accepted, the command says so. If the number belongs to another problem, the command stops.

`630/K`, Indivisibility, is a train problem. The statement asks how many integers from 1 to `n` are not divisible by any integer from 2 to 10. The sample is input `12`, output `2`. There are 10 official tests and 37 submissions, 5 of them wrong answers. Submission `217126120` passed 0 tests. Submission `208939622` is a different example, on `4/A`: a runtime error whose function uses a name that was never defined.

## 7. What is deliberately not done

The case files do not contain teacher feedback. A Harbor instruction does: the default comment is `try again`, and `--feedback` replaces it when a teacher model has produced a comment.

The case files do not contain Harbor directories for all 119,364 submissions. Building that many copies of the official tests would duplicate the answer key. Materialize a directory only for a case you are about to run.

Programs are not re-run while the JSONL is built. "Failed" means Codeforces recorded a verdict other than `OK`. `--check` on a single Harbor task is the place that re-runs the student program and the accepted program.

Interactive problems, file-input problems, and problems with a custom checker are not in the 119,364. Their failed submissions are counted in the manifest and left out, because a token comparison would not be the judge those problems use.

## 8. Checks

```bash
uv run pytest tests/integration/test_show_example.py tests/integration/test_export_harbor_task.py -v
```

The first file checks the five wrong answers on `630/K`, opens submission `217126120`, checks that `16156177` is accepted, opens the runtime error on `4/A`, and checks that a submission from another problem is not returned.

The second file checks that the 901 problems occupy exactly one split, that all 37 submissions of `630/K` inherit train, that a rendered instruction can carry teacher feedback without containing the accepted program or a hidden output, and that a rebuilt case directory keeps every problem in one file and keeps all five `630/K` failures in train.
