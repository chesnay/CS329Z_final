# Repair tasks: a failed submission plus the statement

The full logic, from the stored rows through the case files, is in [LOGIC.md](LOGIC.md).

The student starts from a program Codeforces already rejected, together with the problem statement. The job is to fix that program. This is the setup for a synthetic student who receives teacher feedback and then debugs their own code.

`show_example.py` only prints that pair. `export_harbor_task.py` writes it as a Harbor task.

```bash
uv run python data/example_code/export_harbor_task.py --check-split
uv run python data/example_code/export_harbor_task.py 630/K --submission 217126120 --check
```

The first command checks the split. The second writes `data/example_code/harbor_tasks/train/630_K__217126120/` and checks two facts: the accepted program passes the official tests, and submission `217126120` does not.

## What the student sees

| Path | Who sees it | Contents |
|---|---|---|
| `instruction.md` | the student | the statement, the samples, the failed submission number and verdict, and a teacher comment |
| `environment/solution.py` | the student, as `/app/solution.py` | the failed program, copied unchanged |
| `tests/` | the verifier, after the student finishes | the official tests |
| `solution/solution.py` | the oracle used for scoring | one accepted program |
| `task.toml` | Harbor | the problem id, the submission id, and the problem's split |

The student is not shown the accepted program or the expected output of a hidden test. A sample output may appear, because the sample is part of the statement. The instruction always ends with a teacher comment. The default comment is `try again`. Pass `--feedback "your comment"` to replace it. The exporter does not invent a substantive hint, and it refuses to write an instruction that already contains the accepted program.

For a small general model, run `tagent.agents.rewrite_student:RewriteStudent` instead of `terminus-2`. Terminus-2 asks for JSON terminal keystrokes, and a 3B model spends the trial repairing that JSON. The rewrite student asks for the whole Python program, writes it to `/app/solution.py`, and stops. Harbor still runs the hidden tests only after that. Set `PYTHONPATH=src` so Harbor can import the agent.

## Split by problem

Submissions are not split on their own. `data/splits/codeforces/train.txt`, `dev.txt`, and `test.txt` each list problem ids. A submission belongs to the split of its `problem_id`.

`check_problem_split` checks three things:

- No problem id appears in more than one file.
- Every problem in the official subset appears in exactly one file.
- No split file names a problem outside that subset.

The current files also keep a whole contest together, which is stronger than a per-problem split: another problem from contest 630 cannot sit in dev or test while `630/K` is in train. The guarantee you asked for is the per-problem one. If `630/K` is train, all 37 of its submissions are train, including every wrong answer and every accepted program.

The task directory is written under a folder named for that split. The exporter refuses to write a train problem into a directory named `dev` or `test`.

## Why this replaced the blank solver task

A blank `/app/solution.py` asks an agent to solve the problem from scratch. That is a different experiment. The student here already has a program, and the teacher comments on that program. Submission `217126120` is the starting program for the example task. The accepted program remains only in `solution/`, where Harbor's oracle can copy it over the student's file to show that the tests are solvable. The student does not receive that file.

## All failed submissions

One repair case is one failed submission. Accepted submissions are not cases. The case files are:

- `data/example_code/cases/train.jsonl`
- `data/example_code/cases/dev.jsonl`
- `data/example_code/cases/test.jsonl`

```bash
uv run python data/example_code/export_harbor_task.py --all-failed
```

Each line has `split`, `problem_id`, `submission_id`, `verdict`, `passed_test_count`, and `source`. The verdict is anything other than `OK`, including wrong answers, runtime errors, time limits, and compilation errors. The official tests are not copied into the line. They stay on the problem, so the same answer key is not repeated once per student. The accepted program is not in these files.

A problem is left out when this verifier cannot grade it: it is interactive, it uses a custom checker, its input is not standard input, or its official tests are incomplete. Those dropped submissions are counted in `cases/manifest.json`.

Train on `train.jsonl` only. `dev.jsonl` is for checking the teacher. `test.jsonl` stays unread until the evaluation. A Harbor directory for one of these cases is still one command:

```bash
uv run python data/example_code/export_harbor_task.py 630/K --submission 217126120 --check
```

## Functions

| Function | Role |
|---|---|
| `check_problem_split` | reports any problem that is missing or in two splits |
| `submission_split` | the split shared by every submission of one problem |
| `render_instruction` | statement, verdict, and a teacher comment (`try again` unless replaced) |
| `build_failed_dataset` | writes every failed submission into the jsonl file of its problem's split |
| `export_harbor_task` | writes one Harbor directory for one of those submissions |
| `program_passes` | runs a program against the exported official tests |
