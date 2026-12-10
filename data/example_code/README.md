# Showing one Codeforces problem

The full account of the repair dataset, the split, and the Harbor task is [LOGIC.md](LOGIC.md). Harbor command details are in [HARBOR.md](HARBOR.md). The how-to for running one saved submission in Harbor is in [../README.md](../README.md), under "How to run one case in Harbor".

`show_example.py` prints one problem from the official Codeforces subset: the question, every saved submission, the incorrect submissions, the judge tests, and one accepted program.

Run it from the repository root:

```bash
uv run python data/example_code/show_example.py --help
```

`--help`, `-h`, and `-help` print the same explanation.

## Data

| File | What it supplies |
|---|---|
| `data/interim/codeforces_official_subset/problems.parquet` | Statement, samples, official tests, editorial |
| `data/interim/codeforces_official_subset/submissions.parquet` | Python 3 programs and Codeforces verdicts |
| `data/splits/codeforces/train.txt`, `dev.txt`, `test.txt` | Which split the problem belongs to |

The subset has no golden-solution column. A working solution is the shortest submission whose verdict is `OK`. If two accepted programs have the same length, the smaller submission number is used.

An incorrect submission is any row whose verdict is not `OK`. That includes `WRONG_ANSWER`, `RUNTIME_ERROR`, `TIME_LIMIT_EXCEEDED`, `COMPILATION_ERROR`, and the other non-OK verdicts. The `source` field is the program that was submitted. The dataset does not store the text that program printed.

An editorial is a written explanation. It is printed only in the full report, and only when the problem has one. It is not treated as the solution program.

## Commands

| Command | What it prints |
|---|---|
| `show_example.py` | Full report for `630/K` |
| `show_example.py PROBLEM` | Full report for that problem id, for example `4/A` |
| `show_example.py PROBLEM --incorrect` | Only the submissions that were not accepted |
| `show_example.py PROBLEM --submission NUMBER` | The program for that submission number on this problem |
| `show_example.py --help` | The command list and these explanations |

`--submission` and `--incorrect` together print the single program. Help does not load the Parquet files.

The full report contains:

1. The title, split, contest, rating, tags, and limits.
2. The statement, input format, output format, note, and samples.
3. Every submission: number, verdict, tests passed, time, and memory.
4. That same table restricted to the incorrect submissions.
5. The official tests, each with its input and expected output.
6. The shortest accepted program.
7. The editorial, when one is stored.

The incorrect list does not print each program. Use `--submission` for the program text. If that submission was accepted, the command says so and still prints the program. If the number is not among this problem's saved submissions, the command stops with an error.

## Examples

`630/K` (Indivisibility) is in the train split. It has 37 saved submissions, 5 of them wrong answers, 10 official tests, and an editorial.

```bash
uv run python data/example_code/show_example.py
uv run python data/example_code/show_example.py 630/K --incorrect
uv run python data/example_code/show_example.py 630/K --submission 217126120
```

Submission `217126120` is a wrong answer. It divides with `/`, so the result is a float. The shortest accepted program, `16156177`, divides with `//`.

```bash
uv run python data/example_code/show_example.py 4/A --submission 208939622
```

Submission `208939622` on `4/A` (Watermelon) is a runtime error. The function uses a name that was never defined and is called with no argument.

```bash
uv run python data/example_code/show_example.py 630/K --submission 16156177
```

Submission `16156177` was accepted, so the command reports that it is not an incorrect answer and then prints the program.

## Tests

`tests/integration/test_show_example.py` checks the incorrect list for `630/K`, opens submission `217126120`, checks that `16156177` is accepted, opens the runtime error on `4/A`, and checks that a submission from another problem is not returned.

```bash
uv run pytest tests/integration/test_show_example.py -v
```
