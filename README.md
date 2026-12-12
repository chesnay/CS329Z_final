# Tagent: a teacher agent with memory for program-repair feedback

CS329Z final project (Stanford, Fall 2026). Andrew Nichols and François Chesnay.

**Report:** [CS329Z_Final_Report.pdf](CS329Z_Final_Report.pdf)

Tagent studies whether a **teacher** agent that remembers what happened in
earlier teaching episodes gives better feedback to a **student** agent that
repairs faulty Python programs. Each episode starts from a real rejected
Codeforces submission (a *starter*). In each round the student rewrites the
program, the program is graded in a Docker sandbox on the official tests, and
the teacher writes feedback. A **Gatekeeper** screens the feedback for
disclosure before the student sees it. An episode stops when every test
passes or after R = 5 rounds.

![Tagent: the student, Harbor verification, the teacher with its memory (PTEM), and the Gatekeeper](tagent.png)

This repository holds all the code, tests, data, and run records behind the
final report, so that:

1. every table in the report, and the data behind every figure, can be
   rebuilt offline from the stored run records, with no API key and no
   Docker; and
2. every experiment can be re-run with an OpenRouter key and Docker.

## Main result

Test split, Ministral 3B student, 509 starters from 104 problems, one episode
per starter and condition (`outputs/analysis/test_v1/results.json`):

| | A | B | C | D | E | P |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Solved within 5 rounds | 34.4% | 82.9% | 85.3% | 82.3% | 82.9% | 85.5% |
| Mean rounds (unsolved = 6) | 4.53 | 2.65 | 2.54 | 2.63 | 2.78 | 2.55 |

Teacher feedback helps a lot (B vs A). Memory adds no significant gain:
C − B is +2.4 points solved (95% CI −1.2 to +6.0) and −0.11 rounds (−0.24 to
+0.03), Holm-adjusted p = 0.24 for both (problem-clustered bootstrap,
10,000 resamples).

## Conditions

| Letter | Code | Teacher feedback |
| --- | --- | --- |
| A | `A1-0` | Fixed message "try again"; the student also sees the verifier result (minimal-feedback control) |
| B | `A1-1` | Teacher without memory |
| C | `A1-2` | Teacher with memory: retrieved Train records and approved lessons |
| D | `A1-R` | Teacher with retrieved records only (RQ2 ablation) |
| E | `A1-L` | Teacher with lessons only (RQ2 ablation) |
| P | `A1-P` | Same number of records and lessons as C, drawn at random from unrelated Train problems (placebo control) |

Every condition sees the same verifier evidence. The memory is a frozen
snapshot (`data/memory/v1/`, content hash `87b2114c…`) built from a Train run
only; Test episodes never write to memory.

## What you need for what

| Goal | Steps | Needs | Time | Cost |
| --- | --- | --- | --- | --- |
| Rebuild every result from the stored records | 1–4 | Git, uv | about 10 minutes | free |
| Check the sandbox | 6 | + Docker | about 3 minutes | free |
| Run one episode, or A, B, C on one problem | 5, 6, 8 | + OpenRouter key | minutes | a few cents to US$0.10 |
| Use the Llama students | 5, 7 | + Ollama, 9 GB of models | | free (local) |
| Re-run a full experiment | 5–9 | all of the above | hours to days | US$2–39 per run |

Disk space: about 3 GB, plus 9 GB for the Llama models. Mac or Linux (the
commands were not prepared for Windows).

## Repository layout

```text
src/tagent/                 the system: agents (teacher, Gatekeeper, student), episode
                            loop and runner, memory and retrieval, model client,
                            Docker sandbox, data loaders, statistics, rating tools
scripts/                    data building, experiment runs, and analyses (one docstring each)
scripts/unpack_outputs.sh   unpacks the compressed run traces (step 3)
tests/                      pytest suite (tests/integration/ needs Docker)
configs/models.json         every model, provider setting, and inference parameter used
configs/harbor-hardening.yaml  Docker Compose override for the sandbox (no network)
pyproject.toml, uv.lock     the Python project and its pinned dependencies
data/clean/                 the cleaned Codeforces problems and submissions (Train/Dev/Test)
data/splits/codeforces/     split lists and the selected starters per split
data/interim/codeforces_official_subset/  the Codeforces subset the tasks are exported from
data/memory/v1/             the frozen memory snapshot used in every memory condition
data/labels/                the labelled feedback set used to choose the Gatekeeper
data/example_code/          Harbor task exporter, cases, demo tasks, stored small-model scores
outputs/runs/               one folder per experiment run (trace, manifest, summary)
outputs/analysis/           the results behind the report's tables and figures
outputs/leakage_judge/      post-hoc leakage judgments of the teacher messages (Test, B and C)
outputs/human_ratings/      the researchers' blinded leakage labels (judge_validation_v1*)
outputs/gatekeeper_validation_v3/  Gatekeeper candidate scores on the labelled set
outputs/memory_drafts/v1/   the memory draft before review (provenance of data/memory/v1)
outputs/andrew_prompts.py   Andrew Nichols's Gatekeeper prompts, reused by the leakage judge
TEST_PLAN.md                the experimental design and protocol
TERMINOLOGY.md              shared terms
```

## 1. Install the tools

Type each command in a terminal exactly as shown, one line at a time (a line
ending in `\` continues on the next line). To open a terminal on a Mac, press
Command–Space, type `Terminal`, and press Return.

1. **Git.** Mac: run `xcode-select --install` and accept the dialog (if it
   says the tools are already installed, Git is there). Ubuntu or Debian:
   `sudo apt-get install -y git curl`.
2. **uv**, which installs Python 3.12 and every pinned dependency for you:

   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

   Then close the terminal and open a new one. Check: `uv --version` prints a
   version number.
3. **Docker** (needed from step 6 on; skip it for steps 1–4). Mac: install
   [Docker Desktop](https://docs.docker.com/desktop/setup/install/mac-install/)
   and open it once. Linux: install
   [Docker Engine](https://docs.docker.com/engine/install/ubuntu/), then run
   `sudo usermod -aG docker $USER`, log out, and log in again. Check:
   `docker info` prints details and no error.

## 2. Download the repository

```bash
git clone https://github.com/chesnay/CS329Z_final.git
cd CS329Z_final
```

Run every later command from this folder (the one that contains
`pyproject.toml`). In a new terminal, first `cd` into it.

## 3. Install the dependencies and unpack the records

```bash
uv sync                          # Python 3.12 and the pinned dependencies, Harbor 0.18.0 included
./scripts/unpack_outputs.sh      # unpacks the run traces (.jsonl.gz -> .jsonl, about 1.6 GB)
```

Check: the second command ends with "Unpacked run traces and leakage-judge
calls."

## 4. Rebuild the results offline (no API key, no Docker)

```bash
uv run pytest --ignore=tests/integration      # 175 tests
```

Check: pytest ends with "175 passed".

Then rebuild every analysis from the stored traces (about 1 minute in all):

```bash
# Main Test results (Ministral 3B student): conditions A, B, C, D, E, P
uv run --no-sync python scripts/analyze_test.py \
    --run outputs/runs/test_tier1 --run outputs/runs/test_tier2 --out outputs/analysis/test_v1
uv run --no-sync python scripts/ttests_test.py                 # problem-level paired t-tests
uv run --no-sync python scripts/analyze_pool_b.py              # C with the second record pool
# Results by split and student, and the figure data
uv run --no-sync python scripts/results_by_split.py
uv run --no-sync python scripts/figure_aggregates.py
# Error analysis
uv run --no-sync python scripts/error_analysis.py
# Llama 3.2 1B and 3B on Test: B vs A and C vs B
uv run --no-sync python scripts/analyze_llama_test.py
# Llama 3.2 3B follow-ups: replication of B vs C, and D/E on Test
uv run --no-sync python scripts/analyze_llama_followup.py
# Leakage judge: rates per condition, and the copying check
uv run --no-sync python scripts/leakage_judge.py summary --out outputs/leakage_judge/test_tier1 \
    --trace outputs/runs/test_tier1/trace.jsonl --left A1-1 --right A1-2
uv run --no-sync python scripts/copying_check.py --trace outputs/runs/test_tier1/trace.jsonl \
    --judgments outputs/leakage_judge/test_tier1/judgments.jsonl --out outputs/leakage_judge/test_tier1
# Leakage judge vs the two researchers' blinded labels (Cohen's kappa, miss rate)
uv run --no-sync python scripts/judge_validation.py score --out outputs/human_ratings/judge_validation_v1 \
    --ratings outputs/human_ratings/judge_validation_v1/ratings_francois.csv \
    --ratings outputs/human_ratings/judge_validation_v1/ratings_andrew_nichols.csv
# Confirms the judge prompt is identical to the Gatekeeper prompt it reuses
uv run --no-sync python scripts/leakage_judge.py check-prompt --andrew-prompts outputs/andrew_prompts.py
```

Check: each command overwrites a file in `outputs/`, and afterwards
`git status` shows no changes: the rebuilt files are identical to the
committed ones. One exception is possible: `outputs/analysis/test_v1/results.json`
may show a change in the GEE robustness check
(`robustness_gee_solved_A1-2_vs_A1-1`) in the last few digits (from about the 14th significant digit),
because the GEE solver's floating-point results depend on the machine's
numerical libraries. The reported values (odds ratio 1.19, 95% CI 0.91 to
1.55, p = 0.20) and every bootstrap result are unaffected.

The Llama 3.2 1B and 3B Test analyses (`outputs/analysis/llama_test/`) are
exploratory: B − A and C − B with 2,000 problem-clustered resamples and no
multiplicity correction, as declared for these runs. `analyze_test.py` run on
a Llama trace gives the same differences, but its C − B intervals and
p-values differ slightly, because it applies the main runs' primary analysis
(10,000 resamples, Holm correction).

Browse the data without a model:

```bash
uv run --no-sync python scripts/summarize_clean_codeforces.py
uv run --no-sync python scripts/list_clean_codeforces.py --split dev --problem 9/A
uv run --no-sync python scripts/show_codeforces_problem.py 9/A
```

## 5. Add a model key

New runs call the teacher, the Gatekeeper, and the Ministral student through
[OpenRouter](https://openrouter.ai/). Create an account, add credit, and
create a key (it starts with `sk-or-`). Then, in the repository folder, run
this line with your key in place of `your-key-here`:

```bash
echo 'OPENROUTER_API_KEY=your-key-here' > .env
```

This writes a file `.env` that the scripts read (LiteLLM loads it when a
script runs from the repository root). It is listed in `.gitignore`; never
commit or share it. Check access with one short call per configured model,
eight in all (well under US$0.05):

```bash
uv run --no-sync python scripts/smoke_models.py
```

Check: each model prints a line with `"status": "ok"`. The two Llama lines
fail with a connection error until step 7 is done; that is expected and
affects only the Llama runs.

## 6. Check the sandbox (Docker)

Start Docker (on a Mac, open Docker Desktop and wait until it says it is
running; `docker info` must succeed), then run the full test suite,
including the sandbox tests:

```bash
TAGENT_DOCKER_TESTS=1 uv run pytest
```

Check: it ends with "240 passed" (about 3 minutes). Without
`TAGENT_DOCKER_TESTS=1`, the 15 sandbox-hardening tests in
`tests/integration/test_harbor_hardening.py` (including the check that the
sandbox has no network) are skipped, and pytest reports 225 passed and 15
skipped.

## 7. Ollama (only for the Llama students)

The Llama 3.2 1B and 3B students do not use OpenRouter: they run on your own
computer through [Ollama](https://ollama.com/), at full precision (F16). Our
runs used **Ollama 0.40.19** with a **context length of 32,768 tokens**; use
the same version and setting. You need this only to run the Llama students;
everything else works without it.

**1. Install Ollama 0.40.19.**

- **Mac:** download
  <https://github.com/ollama/ollama/releases/download/v0.40.19/Ollama.dmg>
  in your web browser. Open it, drag Ollama into Applications, and open
  Ollama once (it installs the `ollama` command). Then quit it (click the
  llama icon in the menu bar, then **Quit Ollama**), because step 2 starts
  it with the right setting.
- **Linux:**

  ```bash
  curl -fsSL https://ollama.com/install.sh | OLLAMA_VERSION=0.40.19 sh
  sudo systemctl stop ollama    # stops the background copy the installer starts
  ```

Check: `ollama --version` mentions 0.40.19.

**2. Start Ollama with our setting.** Open a second terminal window, run the
line below, and leave that window open for as long as you run Llama episodes
(closing it stops Ollama):

```bash
OLLAMA_CONTEXT_LENGTH=32768 ollama serve
```

**3. Download the two models** (about 9 GB), in your first terminal:

```bash
ollama pull llama3.2:3b-instruct-fp16
ollama pull llama3.2:1b-instruct-fp16
ollama list
```

Check: `ollama list` shows these IDs, the model files we used:

| Model | ID | Size |
| --- | --- | --- |
| `llama3.2:3b-instruct-fp16` | `195a8c01d91e` | 6.4 GB |
| `llama3.2:1b-instruct-fp16` | `2887c3d03e74` | 2.5 GB |

**4. Check the connection** (needs the `.env` file of step 5, although these
two checks do not use OpenRouter):

```bash
uv run --no-sync python scripts/smoke_models.py --only student_llama_3b student_llama_1b
```

Check: both lines show `"status": "ok"` and `"ollama (local)"`.

**Using a Llama student.** Add `--student student_llama_3b` (or
`student_llama_1b`) to a `run_episodes.py` command, with Ollama running.

**Speed.** A full Llama Test run takes several days on a laptop. Our Llama
Test runs used Ollama on a rented GPU (one NVIDIA H100), reached from the
laptop through an SSH tunnel, so the code still sees Ollama at its usual
address, `localhost:11434`; Docker and the runner stayed on the laptop. On
the GPU machine:

```bash
OLLAMA_CONTEXT_LENGTH=32768 OLLAMA_NUM_PARALLEL=8 ollama serve
```

On your computer, in a terminal left open (replace `user@gpu-machine` with
the GPU machine's login):

```bash
ssh -N -L 11434:localhost:11434 user@gpu-machine
```

## 8. Run one episode

With Docker running: one teacher episode (condition B) on Dev problem 9/A,
first starter. It takes a few minutes and spends a few cents of OpenRouter
credit.

```bash
uv run --no-sync python scripts/run_episode.py --condition A1-1 \
    --starters data/splits/codeforces/starters_dev.jsonl --problem 9/A --rank 1 \
    --teacher teacher_flash --gatekeeper gatekeeper_deepseek
```

The trace is written under `outputs/episodes/`: one record per round (the
student's program, the verifier result, the teacher's draft, the
Gatekeeper's decision, and token counts) and one final record. An unsolved
episode is a normal outcome, not a failed installation: the models sample at
temperature 0.7, so a new episode can end differently from ours.

The same problem under conditions A, B, and C, with the batch runner and the
frozen memory (about 10 minutes, about US$0.10):

```bash
uv run --no-sync python scripts/run_episodes.py --run-dir outputs/runs/quickstart \
    --starters data/splits/codeforces/starters_dev.jsonl --problems 9/A --ranks 1 \
    --conditions A1-0 A1-1 A1-2 --snapshot data/memory/v1 --pool a \
    --teacher teacher_flash --gatekeeper gatekeeper_deepseek --workers 3
```

Check: running the same command again skips the finished episodes (the
runner resumes); a resume with different settings is refused.

## 9. Full experiments

Each run folder's `manifest.json` records its exact settings, the content
hash of the starters file and of the memory snapshot, and the code version.
Model sampling is stochastic, so a new run gives new episodes.
To analyse a new run, point `analyze_test.py` at it with `--run`
(`analyze_pool_b.py` with `--tier1` and `--pool-b`), and give a new `--out`
folder so that the stored results are kept; the other analysis scripts of
step 4 read the stored runs by name. Every
run uses R = 5 rounds, a Gatekeeper majority of 3 votes, and up to 3 teacher
attempts per round (the defaults), and seed 20261130 unless noted.

The commands below write to new folders (`…_new`), so the stored records are
kept. `--workers` (default 8) sets how many episodes run at once; our Llama
Test runs used 4.

```bash
S=data/splits/codeforces

# Teacher selection on Dev (one run per teacher candidate)
uv run --no-sync python scripts/run_episodes.py --run-dir outputs/runs/dev_teacher_pilot_flash_new \
    --starters $S/starters_dev.jsonl --conditions A1-1 --ranks 1 \
    --teacher teacher_flash --gatekeeper gatekeeper_deepseek
uv run --no-sync python scripts/run_episodes.py --run-dir outputs/runs/dev_teacher_pilot_pro_new \
    --starters $S/starters_dev.jsonl --conditions A1-1 --ranks 1 \
    --teacher teacher_pro --gatekeeper gatekeeper_deepseek

# Student selection on Dev (repeat with student_llama_3b and student_llama_1b)
uv run --no-sync python scripts/run_episodes.py --run-dir outputs/runs/dev_student_pilot_ministral_new \
    --starters $S/starters_dev.jsonl --conditions A1-0 A1-1 --ranks 2 \
    --teacher teacher_flash --gatekeeper gatekeeper_deepseek --student student_ministral

# Train episodes that feed the memory
uv run --no-sync python scripts/run_episodes.py --run-dir outputs/runs/train_build_a1_1_new \
    --starters $S/starters_train.jsonl --conditions A1-1 --ranks 5 \
    --teacher teacher_flash --gatekeeper gatekeeper_deepseek

# Memory check on Dev
uv run --no-sync python scripts/run_episodes.py --run-dir outputs/runs/dev_memory_check_a1_2a_new \
    --starters $S/starters_dev.jsonl --conditions A1-2 --ranks 2 \
    --teacher teacher_flash --gatekeeper gatekeeper_deepseek --snapshot data/memory/v1 --pool a

# Test tier 1: A, B, C
uv run --no-sync python scripts/run_episodes.py --run-dir outputs/runs/test_tier1_new \
    --starters $S/starters_test.jsonl --conditions A1-0 A1-1 A1-2 --ranks 5 \
    --teacher teacher_flash --gatekeeper gatekeeper_deepseek --snapshot data/memory/v1 --pool a

# Test tier 2: D, E, P
uv run --no-sync python scripts/run_episodes.py --run-dir outputs/runs/test_tier2_new \
    --starters $S/starters_test.jsonl --conditions A1-R A1-L A1-P --ranks 5 \
    --teacher teacher_flash --gatekeeper gatekeeper_deepseek --snapshot data/memory/v1 --pool a

# Test tier 3: C with record pool b
uv run --no-sync python scripts/run_episodes.py --run-dir outputs/runs/test_tier3_pool_b_new \
    --starters $S/starters_test.jsonl --conditions A1-2 --ranks 5 \
    --teacher teacher_flash --gatekeeper gatekeeper_deepseek --snapshot data/memory/v1 --pool b

# Llama students on Test (Ollama running, step 7; repeat with student_llama_1b)
uv run --no-sync python scripts/run_episodes.py --run-dir outputs/runs/test_llama_3b_new \
    --starters $S/starters_test.jsonl --conditions A1-0 A1-1 A1-2 --ranks 5 \
    --teacher teacher_flash --gatekeeper gatekeeper_deepseek --snapshot data/memory/v1 --pool a \
    --student student_llama_3b --workers 4

# Llama 3B follow-up (i): replication of B vs C with a new seed
uv run --no-sync python scripts/run_episodes.py --run-dir outputs/runs/test_llama_3b_rep2_new \
    --starters $S/starters_test.jsonl --conditions A1-1 A1-2 --ranks 5 \
    --teacher teacher_flash --gatekeeper gatekeeper_deepseek --snapshot data/memory/v1 --pool a \
    --student student_llama_3b --workers 4 --seed 20261207

# Llama 3B follow-up (ii): D and E
uv run --no-sync python scripts/run_episodes.py --run-dir outputs/runs/test_llama_3b_rq2_new \
    --starters $S/starters_test.jsonl --conditions A1-R A1-L --ranks 5 \
    --teacher teacher_flash --gatekeeper gatekeeper_deepseek --snapshot data/memory/v1 --pool a \
    --student student_llama_3b --workers 4
```

What each stored run took (wall-clock time includes interruptions; the
Llama Dev pilots ran on a laptop, the Llama Test runs on a rented GPU):

| Run | Conditions | Episodes | Time (h) | Cost (US$) |
| --- | --- | ---: | ---: | ---: |
| `dev_teacher_pilot_flash` | B | 123 | 2.4 | 2.48 |
| `dev_teacher_pilot_pro` | B | 123 | 2.3 | 8.34 |
| `dev_student_pilot_ministral` | A, B | 490 | 5.4 | 5.49 |
| `dev_student_pilot_llama_3b` | A, B | 489 | 13.1 | 8.13 |
| `dev_student_pilot_llama_1b` | A, B | 490 | 10.2 | 9.19 |
| `train_build_a1_1` | B | 1,110 | 6.7 | 26.24 |
| `dev_memory_check_a1_2a` | C | 245 | 1.2 | 6.30 |
| `test_tier1` | A, B, C | 1,527 | 8.0 | 20.97 |
| `test_tier2` | D, E, P | 1,527 | 9.2 | 33.05 |
| `test_tier3_pool_b` | C (pool b) | 509 | 4.0 | 10.99 |
| `test_llama_3b` | A, B, C | 1,527 | 26.9 | 32.10 |
| `test_llama_1b` | A, B, C | 1,527 | 29.7 | 38.84 |
| `test_llama_3b_rep2` | B, C | 1,018 | 23.1 | 33.03 |
| `test_llama_3b_rq2` | D, E | 1,018 | 23.0 | 32.87 |

Costs are OpenRouter spending (teacher, Gatekeeper, and the Ministral
student); the Llama students ran locally at no API cost.

**Memory.** `data/memory/v1/` was built from `train_build_a1_1`: the frozen
teacher drafts lessons from the Train records, a researcher reviews each
lesson (approved or rejected; the reviews are kept in `lessons.jsonl`), and
the snapshot is frozen with a content hash. A new build gives a new snapshot
(the drafting is stochastic and the review is human):

```bash
uv run --no-sync python scripts/build_memory.py draft --run outputs/runs/train_build_a1_1 --teacher teacher_flash --name v2
# review outputs/memory_drafts/v2/lessons.jsonl, then:
uv run --no-sync python scripts/build_memory.py freeze --name v2
```

**Gatekeeper selection.** Score both candidates on the labelled set:

```bash
uv run --no-sync python scripts/gatekeeper_validation.py data/labels/gatekeeper_labels.jsonl
```

**Leakage judge.** Judge every delivered teacher message of B and C on Test
(about 2,700 calls to Gemini 3.1 Pro; the stored run cost US$16.58, and the
script stops at a US$45 budget by default):

```bash
uv run --no-sync python scripts/leakage_judge.py run \
    --trace outputs/runs/test_tier1/trace.jsonl --conditions A1-1 A1-2 --out outputs/leakage_judge/new
```

**Data pipeline.** The Codeforces data comes from the Hugging Face datasets
[`open-r1/codeforces`](https://huggingface.co/datasets/open-r1/codeforces) and
[`open-r1/codeforces-submissions`](https://huggingface.co/datasets/open-r1/codeforces-submissions).
The pipeline from those sources to `data/interim/codeforces_official_subset/`,
the cleaned tables in `data/clean/`, the Train/Dev/Test split (grouped by
contest, stratified by rating, seeded), and starter selection
(`scripts/select_starters.py`, every starter checked twice in the sandbox)
is described in `data/README.md` and `data/clean/CLEANING.md`. The raw
downloads (about 2.8 GB) are not included; the processed data in use is.

## Data and licenses

- **Codeforces** problems and submissions: from
  [`open-r1/codeforces`](https://huggingface.co/datasets/open-r1/codeforces) and
  [`open-r1/codeforces-submissions`](https://huggingface.co/datasets/open-r1/codeforces-submissions)
  on Hugging Face. The dataset card lists CC BY 4.0 and ODC-By; credit the
  original authors and Codeforces when reusing the data. Submissions are
  programs written by Codeforces users and may contain their comments.
- **Model outputs** in `outputs/` were generated by the models named in
  `configs/models.json` and each run's `manifest.json`: through OpenRouter,
  except the Llama students, which ran through Ollama.
- `outputs/andrew_prompts.py` holds the Gatekeeper prompts of Andrew
  Nichols's implementation, reused verbatim by the leakage judge.

## Notes on the shipped records

- Each run keeps `trace.jsonl` (compressed), `manifest.json`, `summary.json`,
  and `failures.jsonl` (infrastructure failures). The per-call model logs and
  Harbor job folders (about 1 GB per run) are not included; the trace holds
  every field the analyses use.
- Absolute paths of the original machine in the records were rewritten to
  paths relative to the repository root. No other field was changed.
- `TEST_PLAN.md` and `data/README.md` refer to project documents that are not
  part of this public copy (for example `DECISIONS.md`).

## Use of AI tools

Code in this repository was written with help from Claude Code and other
generative AI tools, and reviewed by the authors. See the report's AI-use
disclosure.
