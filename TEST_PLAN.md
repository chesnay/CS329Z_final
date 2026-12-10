# Tagent Test Plan

## 0. Scope and Authority

This document is the authoritative experimental design and protocol for
Tagent's current research stage, **A1 — Teacher Memory**.

- Terminology: `TERMINOLOGY.md` (normative definitions; not restated here).
- System requirements: `REQUIREMENTS.md`.
- Planned architecture and process model: `docs/design/PROJECT_DIAGRAM.md`.
- Research data flow and dataset handling: `DATA_PIPELINE.md`.
- Candidate tools and frameworks: `TOOLS.md`.
- Decision log: `DECISIONS.md`.
- Provisional future stages (A2, B1, B2): `docs/design/ROADMAP.md`.
- Evaluation methods and the evaluation levels used in Section 2.3:
  `docs/design/EVALUATION.md` (reference, not protocol).

An overview of the planned evaluations is in Section 2.3.

Other documents should reference this plan rather than restate the protocol.
Material changes to it should be recorded in `DECISIONS.md`. Where a protocol
detail is still open, Section 14 says so; open details must not be decided
silently during implementation.

---

## 1. Research Questions

This section is the canonical statement of the Tagent research questions.

### Overarching Research Question

> Can a teacher agent use information from prior teaching interactions to
> improve the effectiveness of its feedback without directly providing the
> solution?

The program decomposes this broad question into controlled research questions
rather than optimizing the entire teacher-student system at once.

### RQ1 — Memory Effect

> Does equipping the teacher with persistent teacher experience memory improve
> teaching outcomes relative to an otherwise equivalent no-memory teacher, with
> the student held fixed/controlled?

### RQ2 — Memory Ablation

> Which components of persistent teacher experience memory contribute to its
> effect on teaching outcomes?

### RQ3 — Human Validation

> Do human evaluators find feedback from the memory-equipped teacher more
> helpful than feedback from the no-memory teacher?

Below, persistent teacher experience memory is abbreviated as PTEM
(`TERMINOLOGY.md`). RQ1 and RQ2 are addressed by the A1 machine-student
experiment. RQ3 concerns human rating of teacher feedback, if feasible within
the course timeline (Section 11). The minimal-feedback control supports a
separate contrast (the value of substantive feedback) that is not part of RQ1.

---

## 2. A1 Design Summary

A1 holds one fixed/controlled simulated student constant and varies the
teacher. Every condition runs on the same Test set, starting from the same
fixed faulty programs (Section 4), so comparisons are paired.

The teaching interaction itself is **Do** in every condition; the treatment
is whether experience gathered by **Learn** on Train episodes is available
(`TERMINOLOGY.md` Section 6).

### 2.1 Conditions

| Condition                        | Teacher Feedback          | Persistent Teacher Experience Memory              | Status                     |
| -------------------------------- | ------------------------- | ------------------------------------------------- | -------------------------- |
| **A1-0 Minimal-Feedback Control** | Minimal, e.g. "Try again" | —                                                 | Primary                    |
| **A1-1 No-Memory Teacher**       | Substantive, Gatekeeper-checked | Off                                               | Primary                    |
| **A1-2 Memory-Equipped Teacher** | Substantive, Gatekeeper-checked | Records + Lessons (full)                          | Primary                    |
| **A1-R Records only**            | Substantive, Gatekeeper-checked | Feedback/outcome records only                     | Excursion 1 (RQ2), planned |
| **A1-L Lessons only**            | Substantive, Gatekeeper-checked | Generalized teaching lessons only                 | Excursion 1 (RQ2), planned |
| **A1-P Placebo memory**          | Substantive, Gatekeeper-checked | Size/format-matched memory unrelated to the current case | Excursion 2, optional      |

The minimum primary experiment is A1-0, A1-1, and A1-2. Excursions reuse the
same frozen Test set and the same Train-built memory snapshot. Other candidate
ablations (for example, model or retrieval-strategy variations) are not
planned; they are listed in `docs/design/ROADMAP.md` Section 7.

### 2.2 Contrasts

| Comparison                           | Estimates                                                       | Why useful                                                                                 | Anticipated analysis (confirm after Dev pilot)                                                                                       |
| ------------------------------------ | --------------------------------------------------------------- | ------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------ |
| **A1-2 vs A1-1** (confirmatory)      | RQ1 memory effect                                               | Directly answers RQ1                                                                       | Paired comparison on shared starting programs, accounting for repeated samples and problem-level grouping (for example, a clustered bootstrap or mixed-effects model) |
| A1-1 vs A1-0 (secondary)             | Value of substantive feedback beyond another attempt            | Shows whether teaching helps at all; diagnoses ceiling effects                             | Same paired, clustered approach                                                                                                      |
| RQ2 2×2 factorial: A1-1, A1-R, A1-L, A1-2 (secondary) | RQ2: contribution associated with records, with lessons, and their interaction | Identifies what kind of experience is useful; can reveal components with opposing effects  | Factorial analysis within the same paired, clustered approach, with multiplicity adjustment across the RQ2 estimates                 |
| A1-2 vs A1-P (optional)              | Relevant experience vs added context, tokens, or generic advice | Tests the most likely alternative explanation for a positive RQ1 result                    | Same paired, clustered approach, reported as exploratory                                                                             |

**RQ1 interpretation.** A1-2 vs A1-1 estimates the effect of PTEM as
implemented: the memory content together with the memory section that
presents it. Without a context control, a positive result is reported as the
effect of that package, not as evidence that prior teaching experience per se
is what helps. Alternative explanations (added context or tokens, memory-use
instructions, generic distilled pedagogy) are addressed in part by A1-P when
it is run, depending on its content (Section 6.2; `DECISIONS.md` ED2).

**RQ2 factorial structure.** The RQ2 conditions form a 2×2 factorial; no new
conditions are added to express it:

|             | Lessons Off      | Lessons On         |
| ----------- | ---------------- | ------------------ |
| Records Off | A1-1 (none)      | A1-L (lessons only) |
| Records On  | A1-R (records only) | A1-2 (records + lessons) |

It estimates the average change in outcomes associated with presenting
records, with presenting lessons, and their interaction, under this design.
Lessons are distilled from the same Train records, so the factors manipulate
what the teacher is shown, not what was learned. The estimates do not by
themselves establish a mechanism.

RQ2 is a planned secondary analysis. It is **not** conditional on RQ1 being
statistically significant: if RQ1 is null, RQ2 may still show components with
opposing effects, and such results are reported as secondary or descriptive.

### 2.3 Evaluation Summary

This subsection orients readers to the evaluations A1 performs. It defines
nothing new: the cited sections are authoritative, and if this summary
conflicts with them, they govern and this summary is corrected. Items marked
open are tracked in Section 14 and must be fixed before confirmatory Test
evaluation.

**What is evaluated.** The object of evaluation is the teacher's feedback
policy under each condition (Section 2.1), measured by the downstream repair
outcomes of one fixed/controlled student starting from fixed faulty programs
(Sections 4.1, 5.1). The student is held constant, not evaluated. The
Gatekeeper is evaluated only as a safeguard (Section 7).

**Meanings of "test".**

| Term | Meaning in this plan | Sections |
| ---- | -------------------- | -------- |
| **Test** (partition) | Held-out data used only for final evaluation with the frozen memory snapshot | 3.1, 3.3 |
| **Executable tests** (correctness grader) | Run by the harness on student programs; determine repair success. They measure research outcomes; they are not application unit tests. Exact definition open | 4.2, 4.3, 8 |
| **Student-visible test evidence** vs **held-out grading tests** | Visible evidence resembles what a learner sees when running their own code. Where the data allow, repair success is graded on a suite that includes tests not visible to the student; otherwise a special-casing check is applied. Separation open (ED3) | 4.3 |
| **Experimental contrasts** and statistical tests | Comparisons between conditions that answer RQ1 and RQ2 | 2.2, 9 |
| **Leakage, Gatekeeper, and human evaluations** | Separate measurements of solution disclosure, safeguard behavior, and human-rated feedback quality | 7, 8, 11 |
| **Software unit and integration tests** | pytest tests (and selected `grader.py` checks) verifying that the Tagent implementation works. Passing them is not evidence that teaching is effective. `grader.py` is unrelated to the correctness grader | `REQUIREMENTS.md` FR-15 |

**The executable-test evaluation loop** (Section 4.2 governs):

1. At episode start, the harness confirms that the fixed faulty program fails
   its tests. Case eligibility also requires that a reference solution passes
   them (`DATA_PIPELINE.md` Section 4).
2. In each feedback round, Gatekeeper-accepted teacher feedback (in A1-0, the
   fixed minimal message; if regeneration is exhausted, the open exhaustion
   fallback in Section 7) reaches the student, the student produces a revised
   program, and the harness executes it against the executable tests in the
   approved execution mechanism.
3. A pass is repair success: the round is recorded and the episode stops. A
   failure returns permitted evidence for the next round, until the round
   limit R.
4. Gatekeeper regeneration attempts do not consume rounds. Every execution
   result is recorded in the experimental trace (Section 12).

These per-round results are the objective evidence behind E1–E6 below. Which
test suite establishes episode-start failure and per-round success, which
evidence is returned after a failure, and R are open (ED3, ED4).

**Evaluation levels.** Planned evaluations are classified using the five
levels defined in `docs/design/EVALUATION.md` ("Evaluation Philosophy"):
component-level, workflow-level, end-to-end, human, and operational. An
evaluation that genuinely spans two levels lists them as primary / secondary.
End-to-end repair outcomes carry the confirmatory claim; the other levels
explain, safeguard, or qualify it. A level describes what is examined, not
whether the result is research evidence: Gatekeeper false acceptance and false
rejection (E8) and unit tests of Tagent code (E14) are both component-level,
but only E8 evaluates the research system. The Role column keeps them
distinct.

**Planned evaluations.**

| #   | Evaluation | Level (primary / secondary) | Mechanism | Principal outcome | Comparison | Role | Status | Sections |
| --- | ---------- | --------------------------- | --------- | ----------------- | ---------- | ---- | ------ | -------- |
| E1  | Repaired-program correctness | End-to-end | Harness executes each revised program against the executable tests | Per-round pass/fail; repair success | Feeds E2–E6 | Outcome measurement | Grader definition and visible/held-out separation open (ED1, ED3) | 4.2, 4.3, 8 |
| E2  | RQ1 memory effect | End-to-end | Paired analysis of E1 outcomes | Primary endpoint (likely success within R) | A1-2 vs A1-1 | **Confirmatory (sole)** | Contrast decided; R, endpoint, statistical design open (ED4) | 2.2, 8, 9 |
| E3  | Value of substantive feedback | End-to-end | Same | Same endpoint; also diagnoses ceiling effects | A1-1 vs A1-0 | Secondary | Contrast decided; A1-0 message open | 2.2, 5.4 |
| E4  | RQ2 records × lessons | End-to-end | 2×2 factorial with multiplicity adjustment | Records, lessons, and interaction estimates | A1-1, A1-R, A1-L, A1-2 | Secondary; not conditional on RQ1 | Design decided; memory schemas and retrieval open | 2.2, 6.2 |
| E5  | Context (placebo) control | End-to-end | Same paired approach | Same endpoint | A1-2 vs A1-P | Optional; exploratory | Whether run, and content, open (ED2) | 2.2, 6.2 |
| E6  | Success by round; rounds to pass | End-to-end / workflow-level | E1 per-round results | Success-by-round curves and round-1 success (secondary); rounds to pass among successes (diagnostic) | All conditions | Secondary / diagnostic | Metrics decided; R open (ED4) | 8 |
| E7  | Solution leakage | Component-level (the accepted feedback itself) / workflow-level (the teacher→Gatekeeper loop that produced it) | Disclosure rubric applied with some independence from the Gatekeeper, e.g., a separate judge or a human-labeled sample | Leakage by condition | Gatekeeper-checked conditions | Secondary | Rubric and method open (ED5) | 7, 8 |
| E8  | Gatekeeper performance | Component-level / workflow-level | False acceptance/rejection against independent leakage labels; trace counts | False acceptance/rejection where measurable; rejection, regeneration, and exhaustion rates | By condition | Secondary; research evaluation | Implementation, cap, and fallback open; false acceptance/rejection depends on ED5 | 7, 8 |
| E9  | Feedback quality | Component-level | LLM judge, kept distinct from executable correctness; optional student appraisal | Defined feedback-quality dimensions | By condition | Diagnostic | Judge rubric, model, and validation open | 4.4, 8 |
| E10 | Process diagnostics | Workflow-level | Experimental-trace review; failure taxonomy | Failure categories; memory retrieval/use characteristics | By condition | Diagnostic | Taxonomy refined from evidence | 8, 12, 13 |
| E11 | RQ3 human evaluation | Human | Human raters rate feedback; they do not act as students | Candidate measures: preference, helpfulness, clarity, relevance, perceived disclosure | A1-2 vs A1-1 feedback | RQ3; if feasible | Protocol and sample size open | 11 |
| E12 | Resource use | Operational | Experimental-trace accounting, including Gatekeeper attempts | Model calls, tokens, cost, latency; Learn and Do phases separately | All conditions | Secondary | Compute budget rules and failure/recovery reporting open | 5.1, 8, 12 |
| E13 | Contamination and reproducibility checks | Research-validity safeguard (not an evaluation level) | Problem-grouped split; eligibility checks; Train-only, audited, frozen snapshot; Test isolation; reproducibility rerun | Checks pass; snapshot identifier in every Test trace | — | Validity safeguard | Principles decided; split open (ED1); reproducibility check pending | 3, 6, 12, 14 |
| E14 | Software verification | Component-level / workflow-level (unit / integration tests) | pytest; selected `grader.py` checks; no live model calls where practical | Tests pass | — | Engineering verification; **not research evidence** | Governed by FR-15 | `REQUIREMENTS.md` FR-15 |

**Coverage by level.**

- **End-to-end:** strong; it carries every RQ1 and RQ2 contrast.
- **Component-level:** leakage, Gatekeeper, and feedback-quality evaluations
  are planned, but how the evaluators themselves (Gatekeeper, LLM judges) are
  validated is open (ED5; Section 14).
- **Workflow-level:** diagnostic only, supported by the experimental trace;
  no separate trajectory-evaluation method is planned.
- **Human:** RQ3 only if feasible, plus a human-labeled leakage sample if ED5
  selects one; otherwise absent.
- **Operational:** model calls, tokens, cost, and latency are measured;
  reporting of infrastructure-failure and recovery rates is open (Section 14).

**Reading the results.**

- *Success by round vs rounds to pass.* Success-by-round curves give the
  fraction of all episodes that have succeeded by each round and are the
  preferred comparison. Rounds to pass is computed only among successful
  episodes, so it conditions on success and can differ across conditions
  merely because different episodes succeed (`TERMINOLOGY.md` Section 9).
- *Comparing conditions.* Conditions are paired on shared fixed faulty
  starting programs; repetitions characterize stochastic variation; analyses
  account for repeated samples and problem-level grouping. A1-2 vs A1-1 is the
  only confirmatory contrast. The unit of analysis, clustering structure,
  repetitions, power, and statistical model are open (Section 9; ED4).
- *Train, Dev, and Test.* Train episodes (A1-1 policy) build the PTEM
  snapshot; Dev supports configuration, calibration, and the pilot; Test is
  used only for final evaluation, with the frozen snapshot, isolated episodes,
  and no Test-driven tuning (Sections 3, 6.4).

---

## 3. Data and Splits

Dataset sources, processing, and eligibility are described in
`DATA_PIPELINE.md`.

### 3.1 Partition Roles

| Partition | Permitted use in A1                                                                                                                                                  | Contributes to the A1 memory snapshot |
| --------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------- |
| **Train** | Generate the teaching episodes from which PTEM is built, using the A1-1 teacher policy unless a documented reason requires otherwise                                 | Yes (only source)                     |
| **Dev**   | Development, debugging, configuration and prompt/policy selection, task difficulty calibration, Dev pilot, and power planning                                        | No                                    |
| **Test**  | Final evaluation of a configuration selected without reference to Test outcomes                                                                                      | No                                    |

If DSPy or another optimization procedure is used, it may use Train and Dev
only. Test examples and outcomes must not influence optimization,
configuration selection, or memory.

**Dataset roles (decided 2026-10-14, `DECISIONS.md`).** Codeforces supplies
Train, Dev, and a Test split. CodeStepByStep and Refactory are used only as
**external test sets**, evaluated at the end under the same rules as Test:
never seen during training or development, evaluated with the frozen
configuration and memory snapshot, and isolated per episode (Section 3.3).
The Codeforces Test split measures transfer to unseen problems of the same
source; the external test sets measure transfer to different sources
(function-based exercises rather than contest programs that read input and
print output). Which Test result is primary for the confirmatory contrast is
open (ED4).

### 3.2 Split Principle

For the primary transfer experiment, split by **underlying programming
problem**, not merely by buggy submission: Train and Test should contain
different problems. This prevents Train memory from carrying problem-specific
knowledge that would make Test performance look like transferable teaching
experience.

Splits should also account for provenance, similarity, exercise taxonomy, and
other grouping factors (such as repeated students or related solutions) that
could leak information across partitions. Exact split construction depends on
the structure, size, and usage constraints of the selected datasets, which
must be verified from the data (`DATA_PIPELINE.md`).

The Codeforces split was made on 2026-10-14 (`DECISIONS.md`): 60 / 20 / 20 of
problems, whole contests kept together, stratified by rating band, seed
20261014, giving Train 538, Dev 185, and Test 178 problems
(`data/splits/codeforces/`; method in `data/README.md`).

### 3.3 Test Isolation

- Memory is built from Train only and frozen before Test.
- Every Test episode in a condition uses the same frozen memory snapshot.
- Test episodes are isolated; a Test outcome must not alter memory used by any
  later Test episode.

Online Test-time accumulation (a learning-curve design) is not part of primary
A1; see `docs/design/ROADMAP.md`.

### 3.4 Task Metadata

Exercise taxonomy labels, where used for retrieval, blocking, or analysis, may
be produced manually, programmatically, by an LLM classifier, or by a
combination. The labeling method (and model, if any) is recorded and label
reliability is considered. The taxonomy describes the task, not the student.

---

## 4. Episode Protocol

### 4.1 Starting State

Every experimental episode begins from a **fixed faulty program**: either a
faulty program taken from an appropriate dataset, or a failed student attempt
generated once and then frozen. The same starting artifact is used for the
corresponding episode in every condition. Conditions do not generate their own
initial solutions.

This preserves paired comparisons and prevents stochastic initial generation
from changing the repair problem across conditions.

### 4.2 Steps

1. Load the task and its fixed faulty program; confirm it fails the tests.
2. Provide the teacher with the information permitted by the condition
   (Section 5.2); in A1-0, use the fixed minimal message instead.
3. Generate proposed teacher feedback.
4. Apply the Gatekeeper (Section 7); if rejected, regenerate within the
   bounded protocol.
5. Provide accepted feedback, plus the condition-independent student
   information (Section 4.3), to the student.
6. Obtain the student's revised program.
7. Execute the tests.
8. Record the outcome and measurements in the experimental trace.
9. Stop on success or when the round limit R is reached; otherwise repeat
   from step 2.

A **feedback round** runs from the teacher's receipt of a failed program
through evaluation of the student's next program after accepted feedback.
Gatekeeper regeneration attempts do not consume feedback rounds. The round limit R
is open (Section 14) but must be identical across conditions.

### 4.3 Student Information Parity

The student receives the same non-teacher information in every condition. A1-0
must not be disadvantaged by withholding execution or test evidence provided
in A1-1 or A1-2. The treatment difference is the teacher feedback and memory
condition only.

The student's evidence should resemble what a learner sees when running their
own code: runtime errors and tracebacks, and results on student-visible tests.
It should not include test source or expected outputs for every graded test,
which would permit special-casing. Where the data allow, repair success is
graded on a suite that includes tests not visible to the student; otherwise a
special-casing check is applied. The exact evidence and test separation are
open (`DECISIONS.md` ED3).

### 4.4 Student Appraisal

The harness may ask the student after an episode which feedback, if any, was
most helpful. In primary A1 this is optional and diagnostic only: it may be
recorded, but it is not an RQ2 memory component and is not independent
evidence of teaching effectiveness. Self-reported helpfulness from an LLM
student is not ground truth.

---

## 5. Conditions and Controls

### 5.1 Controlled Factors

| Factor                                                                                          | A1 setting                                                                                                                                                         |
| ----------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Student model, version, policy, instructions, tools, inference settings                         | One fixed/controlled configuration, identical across conditions                                                                                                    |
| Student persistent adaptation                                                                   | Off: no persistent student memory. The student may use current-episode context                                                                                     |
| Teacher model and inference settings                                                            | Identical across A1-1, A1-2, and excursions                                                                                                                        |
| Teacher prompt                                                                                  | One Dev-tuned prompt shared by A1-1, A1-2, and excursions; memory conditions only add a memory section. Any optimization is applied identically, on Train/Dev only |
| PTEM                                                                                            | The manipulated factor (Section 2.1)                                                                                                                               |
| Student profiling                                                                               | Off (Section 5.3)                                                                                                                                                  |
| Richer teacher mechanisms (search, reflection, multiple agents, specialized roles, extra tools) | Off; these are A2 candidates (`docs/design/ROADMAP.md`)                                                                                                            |
| Gatekeeper, cap, exhaustion policy                                                              | Identical for A1-1, A1-2, and excursions (Section 7)                                                                                                               |
| Round limit R and stopping rules                                                                | Identical across all conditions                                                                                                                                    |
| Student information                                                                             | Identical across all conditions (Section 4.3)                                                                                                                      |
| Agent-action recovery policy                                                                    | Identical across conditions; counted in the compute budget                                                                                                         |
| Compute budget                                                                                  | Controlled where required, otherwise measured and reported (Section 8)                                                                                             |

Perfect determinism is not assumed; repeated samples characterize stochastic
variation (Section 9).

### 5.2 Teacher Inputs

In all A1 teacher conditions, the teacher may receive:

- the task / problem statement and permitted task metadata;
- the student's current and prior programs within the teaching episode;
- permitted execution and test evidence;
- current-episode context, including prior teacher feedback in the same
  episode; and
- in memory conditions only, retrieved PTEM.

The A1 teacher shall not receive:

- the golden solution or golden repair;
- tools that expose or analyze a golden solution (reference-comparison tools);
  or
- privileged information through Gatekeeper rejections (Section 7).

Privileged reference-solution analysis, if studied at all, is a candidate A2
mechanism requiring explicit leakage controls. The exact test evidence visible
to the teacher, including whether expected outputs of failing tests are shown,
is open (Section 14).

### 5.3 Student Profiling Excluded

Student profiling is not an A1 factor. A1 uses one fixed, non-adapting
student, so a profile learned during Train and frozen for Test would mainly
test whether a learned characterization of one fixed model helps. That reveals
little about the more important learner-modeling question: whether a teacher
can usefully distinguish among, or track, changing learners. Profiling is
preserved as a future experiment for settings with distinguishable and/or
adapting students (`docs/design/ROADMAP.md`, Section 3).

### 5.4 Model Choice and Ceiling Effects

A student that is too capable may solve tasks without useful feedback,
masking the effect of teaching; a teacher that is too weak may fail for
reasons unrelated to memory. Model capability, not parameter count alone, is
the relevant consideration; a smaller or deliberately less capable student
remains an option. Student capability and task difficulty are calibrated on
Dev under a rule that prevents tuning toward a preferred result:

- the candidate student configurations (model and evidence level) and the
  selection rule are written down before the Dev pilot;
- selection uses only A1-0 and A1-1 Dev results, never A1-2;
- the rule screens out floor and ceiling conditions rather than targeting a
  particular success rate; and
- the selected configuration is frozen before Train episodes (Section 6.4).

Model identity is a controlled factor, never changed casually between
conditions, and a provider or model failure must not silently substitute a
different model.

---

## 6. Memory Protocol

### 6.1 Building the Snapshot (Learn)

1. Run Train teaching episodes with the A1-1 teacher policy.
2. Transform the permitted information from those episodes into memory
   components (Section 6.2) by an explicit procedure. Memory is never created
   by exposing the experimental trace to the teacher; the trace may contain
   information the teacher must never retrieve.
3. Audit the memory contents for prohibited information (Section 6.2).
4. Freeze and version the result as a memory snapshot with an identifier.

Dev episodes contribute nothing to the snapshot. Learn-phase resource use is
recorded separately (Section 8).

### 6.2 Components

| Component                        | Concept                                                                                                                                              | Prohibited content                                                             |
| -------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| **Feedback/outcome records**     | Per-episode records pairing a description of the student's error with the feedback given and the objective outcome that followed; retrieved by relevance to the current case (method open; Test problems are disjoint from Train) | Corrected programs, golden solutions, answer-equivalent code, Test or Dev data |
| **Generalized teaching lessons** | Short statements distilled from multiple records about which kinds of feedback appeared to help, or not, for kinds of errors                         | Task-specific answers or code; Test or Dev data                                |

The exact record schema, lesson schema, distillation method, and retrieval
method are open (Section 14). Student appraisal and student profiles are not
A1 memory components.

For the placebo condition (A1-P), memory content is deliberately unrelated to
the current case while matching size and format as far as practical. A1-P
uses the same memory-section instructions and approximately the same token
budget as A1-2, so it differs only in content relevance. Because Train and
Test problems are disjoint, unrelated Train memory is still teaching
experience and tests retrieval relevance; size-matched non-experience text
tests experience versus context. The choice is open (`DECISIONS.md` ED2).
Across
A1-2, A1-R, A1-L, and A1-P, match context/token budget where practical and
report it where not.

### 6.3 Memory Scope and Lifetime

| Boundary                                 | What may persist in primary A1                                                |
| ---------------------------------------- | ----------------------------------------------------------------------------- |
| Across feedback rounds within an episode | Current-episode context only; not persistent memory; reset at episode end     |
| Across Train episodes                    | PTEM may accumulate (memory conditions only)                                  |
| Across students                          | Not applicable: one student configuration                                     |
| From Dev                                 | Nothing                                                                       |
| Into Test                                | The frozen Train-built snapshot only                                          |
| Across Test episodes                     | Nothing; memory is read-only during Test                                      |
| Student side                             | Nothing; no persistent student memory                                         |

The snapshot identifier is recorded in every Test trace so runs can be
reproduced.

### 6.4 Protocol Ordering and Temporal Control

The A1 steps run in this order:

1. Dev configuration and prompt selection.
2. Freeze the teacher, student, Gatekeeper, evidence, and round
   configuration.
3. Generate Train teaching episodes with the A1-1 policy.
4. Construct and audit PTEM.
5. Freeze and version the memory snapshot.
6. Test evaluation.

A material change to the teacher prompt or configuration after Train episodes
are generated requires regenerating those episodes and rebuilding the
snapshot.

During Test, condition order is randomized or interleaved (for example,
within each fixed faulty starting program) so that provider or model drift
over time is not confounded with condition. The exact scheme is open. Traces
record timestamps and available provider model version identifiers
(Section 12).

---

## 7. Gatekeeper Protocol

The Gatekeeper (`TERMINOLOGY.md`) is narrowly scoped to detecting and
preventing solution leakage. It is **not** a second teacher, a general pedagogical critic, or a
feedback improver, and it must not communicate substantive repair information
to the teacher or student.

Decided:

- The Gatekeeper may accept proposed feedback, or reject it and require
  regeneration.
- If the Gatekeeper uses privileged evidence such as a golden solution, that
  information must not reach the teacher or student, directly or indirectly,
  including through rejection explanations. A rejection communicates only
  enough to require revision.
- Regeneration is bounded by a cap and ends under an explicit exhaustion
  policy.
- The same Gatekeeper, cap, and exhaustion policy apply to A1-1, A1-2, and
  the excursions. A1-0's fixed minimal message is not checked.
- Gatekeeper attempts are traced, included in resource and compute accounting, and
  do not consume feedback rounds.
- Gatekeeper rejection and failure rates are reported by condition.
- The Gatekeeper reduces but does not eliminate leakage risk; its false-acceptance
  and false-rejection behavior should be evaluated where measurable.

Open (Section 14): the solution-disclosure rubric; Gatekeeper implementation;
whether it uses the golden solution;
the regeneration cap; and the exhaustion fallback. Candidate fallbacks include
delivering a fixed minimal message, ending the round without feedback, or
ending the episode as a Gatekeeper failure; none has been adopted.

---

## 8. Outcomes and Metrics

Metric definitions are in `TERMINOLOGY.md` Section 9. Metrics remain
separately visible; no composite objective is used unless one is documented
before it supports conclusions.

| Role             | Measure                                                                                                                         |
| ---------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| Primary (likely) | Success within R feedback rounds, determined by executable tests (R open; the endpoint is fixed before confirmatory evaluation) |
| Secondary        | Success by round (success-by-round curves); round-1 success                                                                     |
| Secondary        | Solution leakage, as operationalized by the protocol and measured with some independence from the Gatekeeper's own decision (for example, a separate judge or a human-labeled sample; method open) |
| Secondary        | Gatekeeper rejection rate, regeneration attempts, and exhaustion rate by condition; Gatekeeper false acceptance/rejection where measurable |
| Secondary        | Model calls, token usage, cost, and latency, with Learn-phase (memory building) and Do-phase (episodes) reported separately     |
| Diagnostic       | Rounds to pass among successes (conditions on success; interpret with success-by-round)                                        |
| Diagnostic       | LLM-judged feedback quality, kept distinct from executable correctness; not a substitute for repair success or RQ3 human evaluation |
| Diagnostic       | Memory retrieval/use characteristics; failure category; optional student appraisal                                              |
| Optional         | pass@k / pass^k, only when independent repeated sampling makes them applicable; never a synonym for sequential feedback rounds  |

Correctness is established by executable tests or another objective grader;
an LLM judge does not replace them where reliable executable evaluation
exists.

---

## 9. Statistical Analysis and DOE

The specific statistical model is not fixed until the dataset, number of
tasks, repetitions, student model, round limit, and Dev pilot behavior are
known. The following principles apply:

- **Experimental structure:** conditions are paired on the same fixed faulty
  starting programs. The exact unit of analysis and clustering structure will
  be finalized after dataset inspection and the Dev pilot. Analyses must
  account for repeated samples from the same starting program and, where
  multiple starting programs share an underlying programming problem, for
  problem-level grouping.
- **Pairing:** use paired comparisons on shared starting programs where
  possible.
- **Power:** a Dev pilot informs the number of starting programs, problems,
  and repetitions.
- **Confirmatory vs secondary:** A1-2 vs A1-1 is the single confirmatory
  contrast, specified before Test results are inspected. Other contrasts are
  secondary or exploratory and are adjusted for multiplicity where needed.
- **One factor at a time:** factors are not varied simultaneously unless the
  design is meant to estimate their separate and interaction effects.
- **Blocking:** task category and difficulty may serve as blocking or
  stratification variables.

Before confirmatory evaluation, define: unit of analysis and clustering
structure; conditions; primary and secondary outcomes; task set and
assignment; repetitions per starting program;
randomization where appropriate; stopping rules and R; memory snapshot;
compute budget; exclusion criteria; infrastructure-failure retry policy;
agent-action recovery policy; and planned comparisons.

---

## 10. Threats and Mitigations

| Threat                                                             | Mitigation                                                                           |
| ------------------------------------------------------------------ | ------------------------------------------------------------------------------------ |
| Student already knows the solutions (ceiling effect)               | Dev calibration of student capability and task difficulty; report A1-0 success       |
| Teacher solution leakage                                           | Gatekeeper; leakage measurement independent of the Gatekeeper; failure analysis      |
| Unreliable Gatekeeper judgments                                    | Measure false acceptance/rejection where possible; identical Gatekeeper across conditions |
| Leakage through memory, including problem-specific knowledge       | Problem-level split; memory audit; records and lessons exclude code and answers      |
| Evaluation contamination                                           | Train-only memory; frozen snapshot; Test isolation; no Test-driven tuning            |
| More context, tokens, or memory-use instructions, rather than relevant experience | Report token use; match budgets where practical; optional placebo (A1-P); interpretation rule (Section 2.2) |
| Weak or unequally tuned baseline                                   | Shared Dev-tuned prompt for A1-1 and A1-2                                            |
| Unequal compute budgets, including Learn-phase cost                | Measure and report Do and Learn resource use separately                              |
| Memory content depends on the policy that generated Train episodes | Generate Train episodes with the A1-1 policy; record it                              |
| Different starting problems across conditions                      | Fixed faulty starting programs (Section 4.1)                                         |
| Different student information across conditions                    | Student information parity (Section 4.3)                                             |
| Regression to the mean if tasks are screened by a failed pre-run   | Screen on Dev or document screening; interpret absolute A1-0 rates accordingly       |
| Stochastic model behavior                                          | Repeated samples per starting program; analysis accounting for repeated samples and grouping |
| Task difficulty imbalance; too few or too homogeneous tasks        | Blocking/stratification; Dev pilot for power; report task characteristics            |
| Memory stores overly task-specific answers rather than lessons     | Content rules (Section 6.2); audit                                                   |
| Silent model or provider substitution                              | Fail visibly; record model identity per call                                         |
| Teacher configuration changed after Train episodes                 | Protocol ordering; rebuild the memory snapshot (Section 6.4)                         |
| Provider/model drift over time confounded with condition           | Randomized or interleaved condition order; record timestamps and model versions (Section 6.4) |
| Configuration tuned toward a preferred result                      | Pre-declared calibration rule using A1-0/A1-1 Dev results only (Section 5.4)         |
| Repair that special-cases visible tests                            | Held-out grading tests where the data allow, otherwise a special-casing check (Section 4.3) |

---

## 11. RQ3 Human Evaluation Protocol

RQ3 asks whether human evaluators find memory-equipped teacher feedback more
helpful than no-memory teacher feedback. Humans rate feedback; they do not act
as students in teaching episodes. A study in which human learners interact
with Tagent as students is deferred (`TASKS.md` D-008).

Candidate measures: preference, helpfulness, clarity, relevance,
appropriateness, and perceived disclosure of the solution. Human evaluation
complements, and does not replace, executable correctness testing.

Before human evaluation begins, specify the participants and recruitment,
number of participants (an earlier proposal concept of about 40 is a design
parameter, not part of RQ3), tasks and feedback items, assignment procedure,
rating method, and analysis. These details are open.

---

## 12. Experimental Trace Fields

Every run produces enough observable information to reconstruct what happened
without relying on hidden model chain-of-thought. The experimental trace is
the research record; logs are operational (`TERMINOLOGY.md` Section 4).
Neither becomes agent memory merely by being stored.

Record, as applicable:

- run, experiment, and condition identifiers;
- task identifier, problem identifier, and taxonomy/classification;
- fixed starting-program identifier;
- teacher, student, and Gatekeeper model identities and configurations,
  including provider-reported model version identifiers where available;
- prompt/instruction text or version identifiers;
- permitted information and tools;
- memory snapshot identifier and memory retrievals;
- student programs and test outcomes;
- proposed teacher feedback, Gatekeeper decisions, declared Gatekeeper inputs,
  regeneration attempts, and accepted feedback;
- tool calls and observable results;
- student appraisal, when recorded;
- feedback round count, stopping reason, and teaching outcome;
- model calls, token usage, cost, timestamps, and latency (Do and Learn
  phases);
- errors, failures, and recovery attempts, distinguishing agent-action
  failures from infrastructure failures; and
- other measurements required to reproduce or analyze the run.

---

## 13. Failure Taxonomy

Initial failure categories, to be refined from evidence:

- student solves without meaningful teaching;
- student fails despite appropriate feedback;
- teacher feedback is incorrect, irrelevant, or too vague;
- teacher feedback reveals too much of the solution;
- Gatekeeper false acceptance or false rejection;
- Gatekeeper regeneration exhausted;
- memory retrieval is irrelevant or introduces misleading experience;
- exercise taxonomy is inaccurate;
- tool failure;
- test/grader failure;
- model/provider failure;
- excessive cost or latency;
- repeated feedback without progress; and
- evaluation contamination.

---

## 14. Decision Register

Settled decisions are logged in `DECISIONS.md`; the most consequential open
items also appear there under Expected Decisions (ED1–ED5). Status of A1
protocol items:

| Item                                                                                       | Status              | Where              |
| ------------------------------------------------------------------------------------------ | ------------------- | ------------------ |
| Research questions; RQ1 baseline (A1-1)                                                     | Decided             | 1, 2               |
| Primary conditions A1-0/A1-1/A1-2; contrasts                                               | Decided             | 2                  |
| RQ2 excursion (A1-R, A1-L), not conditional on RQ1                                         | Decided             | 2                  |
| Placebo excursion (A1-P); RQ1 interpretation rule                                          | Decided as optional | 2, 6.2             |
| RQ2 analyzed as 2×2 factorial                                                              | Decided             | 2.2                |
| Protocol ordering and temporal control                                                     | Decided             | 6.4                |
| Student-configuration calibration rule (principle)                                         | Decided             | 5.4                |
| Train builds memory (A1-1 policy); Dev excluded; frozen, isolated Test                     | Decided             | 3, 6               |
| Problem-level split as preferred principle                                                 | Decided             | 3.2                |
| Fixed faulty starting programs                                                             | Decided             | 4.1                |
| Student information parity                                                                 | Decided             | 4.3                |
| Student appraisal optional/diagnostic                                                      | Decided             | 4.4                |
| Student profiling excluded from A1                                                         | Decided             | 5.3                |
| A1 teacher excluded from golden solutions                                                  | Decided             | 5.2                |
| Gatekeeper scope and parity rules                                                          | Decided             | 7                  |
| Final dataset selection and partitioning (ED1)                                             | Partly decided      | 3.1; `DATA_PIPELINE.md` |
| Train/Dev/Test sizes                                                                       | Open                | 3                  |
| Teacher and student models (student: ED3)                                                  | Open                | 5.4                |
| Teacher policy and student policy details                                                  | Open                | 5.1                |
| Exact A1-0 minimal message                                                                 | Open                | 2.1                |
| Execution/test evidence shown to the student; visible vs held-out tests; test suite establishing episode-start failure and per-round success (ED3) | Open | 4.2, 4.3 |
| Execution/test evidence shown to the teacher, including expected outputs of failing tests  | Open                | 5.2                |
| Correctness test/grader definition (ED1, ED3)                                              | Open                | 8                  |
| Feedback-quality LLM judge: rubric, judge model, and validation                            | Open                | 8                  |
| Record schema, lesson schema, distillation, retrieval                                      | Open                | 6.2                |
| Solution-disclosure rubric; independent leakage measurement (ED5)                          | Open                | 7, 8               |
| Gatekeeper implementation; golden solution use; regeneration cap; exhaustion fallback      | Open                | 7                  |
| Whether A1-P is run; placebo content (ED2)                                                 | Open                | 2, 6.2             |
| Test condition-order randomization scheme                                                  | Open                | 6.4                |
| Round limit R; primary endpoint (ED4)                                                      | Open                | 4.2, 8             |
| Experimental unit and clustering structure (ED4)                                           | Open                | 9                  |
| Repetitions per starting program; power target; statistical model (ED4)                    | Open                | 9                  |
| Compute budget rules                                                                       | Open                | 5.1, 8             |
| Exclusion criteria; infrastructure-failure retry and agent-action recovery policies; reporting of failure/recovery rates by condition | Open | 5.1, 8, 9 |
| Trace schema and storage; operational logging                                              | Open                | 12                 |
| Human-evaluation sample size and protocol                                                  | Open                | 11                 |
| Reproducibility check from documented configuration                                        | Pending             | Before Test        |

---

## 15. Roadmap Summary

| Stage                         | Principal manipulation               | Student          | Status      |
| ----------------------------- | ------------------------------------ | ---------------- | ----------- |
| **A1 — Teacher Memory**       | PTEM                                 | Fixed/controlled | Current     |
| **A2 — Teacher Architecture** | Richer teacher-side mechanisms       | Fixed/controlled | Provisional |
| **B1 — Student Adaptation**   | Student persistent adaptation        | Adapting         | Provisional |
| **B2 — Co-Adaptation**        | Teacher × student adaptation         | Adapting         | Provisional |

Detailed provisional designs, the conditions under which student profiling
becomes informative, and other deferred experiments are in
`docs/design/ROADMAP.md`.
