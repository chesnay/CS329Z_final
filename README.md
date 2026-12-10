# Tagent: a teacher agent with memory for program-repair feedback

CS329Z final project (Stanford, Fall 2026). Andrew Nichols and François Chesnay.

Tagent studies whether a **teacher** agent that remembers what happened in
earlier teaching episodes gives better feedback to a **student** agent that
repairs faulty Python programs. Each episode starts from a real rejected
Codeforces submission (a *starter*). In each round the student rewrites the
program, the program is graded in a Docker sandbox on the official tests, and
the teacher writes feedback. A **Gatekeeper** screens the feedback for
disclosure before the student sees it. An episode stops when every test
passes or after R = 5 rounds.

This repository holds all the code, tests, data, and run records behind the
final report, so that:

1. every table and figure in the report can be rebuilt offline from the
   stored run records, with no API key and no Docker; and
2. every experiment can be re-run with an OpenRouter key and Docker.

## Conditions

| Letter | Code | Teacher feedback |
| --- | --- | --- |
| A | `A1-0` | None: the student sees only the verifier result (minimal-feedback control) |
| B | `A1-1` | Teacher without memory |
| C | `A1-2` | Teacher with memory: retrieved Train records and approved lessons |
| D | `A1-R` | Teacher with retrieved records only (RQ2 ablation) |
| E | `A1-L` | Teacher with lessons only (RQ2 ablation) |
| — | `A1-P` | Teacher given the same amount of unrelated context (placebo control) |

Every condition sees the same verifier evidence. The memory is a frozen
snapshot (`data/memory/v1/`, content hash `87b2114c…`) built from a Train run
only; Test episodes never write to memory.

## Repository layout

```text
src/tagent/            the system: agents (teacher, Gatekeeper, student), episode
                       loop and runner, memory and retrieval, model client,
                       Docker sandbox, data loaders, statistics, rating tools
scripts/               data building, experiment runs, and analyses (one docstring each)
tests/                 pytest suite (tests/integration/ needs Docker)
configs/models.json    every model, provider setting, and inference parameter used
configs/harbor-hardening.yaml   Docker Compose override for the sandbox (no network)
data/clean/            the cleaned Codeforces problems and submissions (Train/Dev/Test)
data/splits/codeforces/ split lists and the selected starters per split
data/interim/codeforces_official_subset/  the Codeforces subset the tasks are exported from
data/memory/v1/        the frozen memory snapshot used in every memory condition
data/labels/           the labelled feedback set used to choose the Gatekeeper
data/example_code/     Harbor task exporter, cases, demo tasks, stored small-model scores
outputs/runs/          one folder per experiment run (trace, manifest, summary)
outputs/analysis/      the results behind the report's tables and figures
outputs/leakage_judge/ post-hoc leakage judgments of the teacher messages (Test, B and C)
outputs/human_ratings/judge_validation_v1*/  the researchers' blinded leakage labels
outputs/gatekeeper_validation_v3/  Gatekeeper candidate scores on the labelled set
outputs/memory_drafts/v1/  the memory draft before review (provenance of data/memory/v1)
TEST_PLAN.md           the experimental design and protocol
TERMINOLOGY.md         shared terms
```

## 1. Setup

Requirements: macOS or Linux, Python 3.12, [uv](https://docs.astral.sh/uv/),
and, for anything that runs a program or a model, Docker
([Mac](https://docs.docker.com/desktop/setup/install/mac-install/),
[Linux](https://docs.docker.com/engine/install/ubuntu/)).

```bash
git clone https://github.com/chesnay/CS329Z_final.git
cd CS329Z_final
uv sync                          # installs the pinned dependencies, Harbor 0.18.0 included
./scripts/unpack_outputs.sh      # unpacks the run traces (.jsonl.gz -> .jsonl, about 1.6 GB)
```

Run every later command from the repository root.

## 2. Offline checks (no API key, no Docker)

```bash
uv run pytest --ignore=tests/integration      # 175 tests
```

Rebuild every analysis from the stored traces. Each command overwrites a
file in `outputs/`. When it finishes, `git status` should show **no changes**:
the rebuilt files are identical to the committed ones.

```bash
# Main Test results (Ministral 3B student): conditions A, B, C, D, E, placebo
uv run --no-sync python scripts/analyze_test.py \
    --run outputs/runs/test_tier1 --run outputs/runs/test_tier2 --out outputs/analysis/test_v1
uv run --no-sync python scripts/ttests_test.py                 # problem-level paired t-tests
uv run --no-sync python scripts/analyze_pool_b.py              # C with the second record pool
# Results by split and student, and the figure data
uv run --no-sync python scripts/results_by_split.py
uv run --no-sync python scripts/figure_aggregates.py
# Error analysis
uv run --no-sync python scripts/error_analysis.py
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

The Llama 3.2 1B and 3B Test analyses (`outputs/analysis/llama_test/`) use
the same contrasts as `analyze_test.py`; to recompute them:

```bash
uv run --no-sync python scripts/analyze_test.py --run outputs/runs/test_llama_1b --out /tmp/llama_1b
uv run --no-sync python scripts/analyze_test.py --run outputs/runs/test_llama_3b --out /tmp/llama_3b
```

Browse the data without a model:

```bash
uv run --no-sync python scripts/summarize_clean_codeforces.py
uv run --no-sync python scripts/list_clean_codeforces.py --split dev --problem 9/A
uv run --no-sync python scripts/show_codeforces_problem.py 9/A
```

## 3. Configure a model key

Live runs call models through [OpenRouter](https://openrouter.ai/). Create a
file `.env` at the repository root containing one line:

```text
OPENROUTER_API_KEY=your-key-here
```

`.env` is listed in `.gitignore`; never commit it. LiteLLM reads it
automatically when a script runs from the repository root. Check access with
about five short calls (well under US$0.05):

```bash
uv run --no-sync python scripts/smoke_models.py
```

Start Docker and check it before any run (`docker info` must succeed). With
Docker running, the full test suite also passes:

```bash
uv run pytest
```

## 4. Run one episode (quick start)

One teacher episode (condition B) on Dev problem 9/A, first starter. It
spends a few cents of OpenRouter credit and takes a few minutes.

```bash
uv run --no-sync python scripts/run_episode.py --condition A1-1 \
    --starters data/splits/codeforces/starters_dev.jsonl --problem 9/A --rank 1 \
    --teacher teacher_flash --gatekeeper gatekeeper_deepseek
```

The trace is written under `outputs/episodes/`: one record per round (the
student's program, the verifier result, the teacher's draft, the
Gatekeeper's decision, and token counts) and one final record. A failed
episode is a normal outcome, not a failed installation.

A small evaluation with all three main conditions on the same problem, using
the batch runner and the frozen memory:

```bash
uv run --no-sync python scripts/run_episodes.py --run-dir outputs/runs/quickstart \
    --starters data/splits/codeforces/starters_dev.jsonl --problems 9/A --ranks 1 \
    --conditions A1-0 A1-1 A1-2 --snapshot data/memory/v1 --pool a \
    --teacher teacher_flash --gatekeeper gatekeeper_deepseek --workers 3
```

The runner resumes: running the same command again skips finished episodes,
and a resume with different settings is refused.

## 5. Reproduce the experiments

Each run folder's `manifest.json` records its exact settings, the content
hash of the starters file and of the memory snapshot, and the code version.
The commands below rebuild every run in `outputs/runs/` (use a new
`--run-dir` to keep the stored records). Model sampling is stochastic, so a
new run gives new episodes; the analyses in Section 2 apply unchanged.
All runs use R = 5 (`--round-limit 5`, the default), seed 20261130 unless
noted, and `--aggregation majority` (the default) for the Gatekeeper.

Common arguments: `T="--teacher teacher_flash --gatekeeper gatekeeper_deepseek"`
and `M="--snapshot data/memory/v1 --pool a"`.

| Run | Purpose | Command |
| --- | --- | --- |
| `dev_teacher_pilot_flash`, `dev_teacher_pilot_pro` | Teacher selection on Dev | `run_episodes.py --starters data/splits/codeforces/starters_dev.jsonl --conditions A1-1 --ranks 1 --teacher teacher_flash` (or `teacher_pro`) `--gatekeeper gatekeeper_deepseek` |
| `dev_student_pilot_{ministral,llama_3b,llama_1b}` | Student selection on Dev | `run_episodes.py --starters …/starters_dev.jsonl --conditions A1-0 A1-1 --ranks 2 $T --student student_ministral` (or `student_llama_3b`, `student_llama_1b`) |
| `train_build_a1_1` | Train episodes that feed memory | `run_episodes.py --starters …/starters_train.jsonl --conditions A1-1 --ranks 5 $T` |
| `dev_memory_check_a1_2a` | Memory check on Dev | `run_episodes.py --starters …/starters_dev.jsonl --conditions A1-2 --ranks 2 $T $M` |
| `test_tier1` | Test: A, B, C | `run_episodes.py --starters …/starters_test.jsonl --conditions A1-0 A1-1 A1-2 --ranks 5 $T $M` |
| `test_tier2` | Test: D, E, placebo | `run_episodes.py --starters …/starters_test.jsonl --conditions A1-R A1-L A1-P --ranks 5 $T $M` |
| `test_tier3_pool_b` | Test: C with record pool b | `run_episodes.py --starters …/starters_test.jsonl --conditions A1-2 --ranks 5 $T --snapshot data/memory/v1 --pool b` |
| `test_llama_1b`, `test_llama_3b` | Generality across students | `run_episodes.py --starters …/starters_test.jsonl --conditions A1-0 A1-1 A1-2 --ranks 5 $T $M --student student_llama_1b` (or `student_llama_3b`) |
| `test_llama_3b_rep2` | Replication of B vs C, new seed | `run_episodes.py --starters …/starters_test.jsonl --conditions A1-1 A1-2 --ranks 5 $T $M --student student_llama_3b --seed 20261207` |
| `test_llama_3b_rq2` | D and E with Llama 3B | `run_episodes.py --starters …/starters_test.jsonl --conditions A1-R A1-L --ranks 5 $T $M --student student_llama_3b` |

Prefix each command with `uv run --no-sync python scripts/` and add
`--run-dir outputs/runs/<name>` and `--workers N`. A full Test tier is about
1,500 episodes and took 7 to 8 hours; it spends OpenRouter
credit for the teacher, Gatekeeper, and student calls.

**Memory.** `data/memory/v1/` was built from `train_build_a1_1`: the frozen
teacher drafts lessons from the Train records, a researcher reviews each
lesson (approved or rejected; the reviews are kept in `lessons.jsonl`), and
the snapshot is frozen with a content hash:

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
`open-r1/codeforces` and `open-r1/codeforces-submissions`. The pipeline from
those sources to `data/interim/codeforces_official_subset/`, the cleaned
tables in `data/clean/`, the Train/Dev/Test split (grouped by contest,
stratified by rating, seeded), and starter selection
(`scripts/select_starters.py`, every starter checked twice in the sandbox)
is described in `data/README.md` and `data/clean/CLEANING.md`. The raw
downloads (about 2.8 GB) are not included; the processed data in use is.

## Data and licenses

- **Codeforces** problems and submissions: from `open-r1/codeforces` and
  `open-r1/codeforces-submissions` on Hugging Face. The dataset card lists
  CC BY 4.0 and ODC-By; credit the original authors and Codeforces when
  reusing the data. Submissions are programs written by Codeforces users and
  may contain their comments.
- **Model outputs** in `outputs/` were generated through OpenRouter by the
  models named in `configs/models.json` and each run's `manifest.json`.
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
