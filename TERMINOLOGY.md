# Tagent Terminology

This document defines terminology used throughout the Tagent project.

Its purpose is to keep research questions, experimental conditions,
architecture, implementation, evaluation, and documentation conceptually
consistent. These definitions should be used across project documents unless a
document explicitly defines a more specialized usage.

---

## 1. Teaching and Interaction

### Feedback Round

One cycle in which the teacher responds to a student's unsuccessful attempt and
the student subsequently attempts the task again.

For the initial Tagent experiments, a feedback round is counted from the
teacher's receipt of a failed student attempt through evaluation of the
student's next attempt after accepted teacher feedback.

A feedback round could be operationally defined from another point in this
cycle if required by a later experimental protocol. The selected boundary must
therefore be explicitly documented and applied consistently.

### Student

The learner in a teaching episode. In current Tagent experiments the student
is an LLM-based agent. In RQ3, humans evaluate teacher feedback; they do not
act as students. A study with human learners as students is deferred
(`docs/design/ROADMAP.md` Section 7).

### Task

The programming exercise as presented in a teaching episode: the problem
statement plus the starter code, tests, metadata, and other information
permitted by the active experimental condition.

A task instantiates one underlying programming problem (Section 5). The
problem, not the task, is the unit used for problem-grouped splits.

### Teacher

The agent responsible for providing pedagogical assistance intended to help
the student identify and correct the problem independently, without directly
providing the solution.

### Teacher Feedback

Information provided by the teacher to help the student identify and correct
a problem independently.

Teacher feedback may include explanations, questions, hints, conceptual
guidance, diagnostic observations, or suggested directions for investigation.
It should not improperly disclose the solution.

A student repairing a program after feedback is not by itself evidence of
conceptual understanding. Claims about understanding require a separate,
appropriate measurement, such as human evaluation.

### Teaching Episode

The complete interaction associated with one student working on one task,
beginning from a fixed faulty program (`TEST_PLAN.md` Section 4.1) and
including any feedback rounds, evaluation of student
attempts, and the final teaching outcome.

A teaching episode ends when the defined success criterion is met or another
stopping condition is reached.

### Teaching Outcome

The observable result of a teaching episode or feedback round.

Examples include whether the student repaired the program, the number of
feedback rounds required, test results, resource use, and other measurements
defined by the experimental protocol.

---

## 2. Teacher and Student Policies

### Fixed/Controlled Student

A student whose behavior-affecting configuration is held sufficiently constant
across experimental conditions to support meaningful comparison.

Relevant controls may include:

- model and version;
- student policy;
- system instructions;
- inference settings;
- available tools;
- current-episode context rules;
- persistent student memory;
- compute budget; and
- other information available to the student.

A fixed/controlled student does **not** mean that every model response must be
identical. LLM behavior may remain stochastic. It means that the experimental
design does not intentionally change student capabilities or persistent
adaptation across the conditions being compared.

In A1, the student is fixed/controlled and does not undergo persistent
cross-episode adaptation.

### Fixed/Controlled Teacher

A teacher whose behavior-affecting configuration is held sufficiently constant
across the experimental conditions relevant to a particular comparison.

A fixed/controlled teacher may still respond differently to different tasks,
student attempts, or permitted context. "Fixed" refers to controlled
experimental configuration, not identical output.

### Memory-Equipped Teacher

A teacher permitted to retrieve and use persistent teacher experience memory
(PTEM) created from prior teaching episodes.

A memory-equipped teacher should otherwise be matched as closely as practicable
to the corresponding no-memory teacher when the purpose of the experiment is
to isolate the effect of memory.

### Minimal-Feedback Control

An experimental control in which the student is permitted another attempt but
receives little or no substantive pedagogical assistance.

For example, the feedback might simply be "Try again."

The minimal-feedback control helps distinguish the value of substantive
teaching from the value of merely allowing another attempt.

### No-Memory Teacher

A teacher that cannot retrieve or use PTEM from earlier teaching episodes.

A no-memory teacher may still use information available within the current
teaching episode, including permitted current-episode context. It may therefore
respond intelligently to the current student attempt without being considered
memory-equipped.

The distinction is **cross-episode persistence**, not whether the teacher has
any context at all.

### Student Policy

The rules, instructions, model configuration, information boundaries, tools,
and decision procedures governing student behavior.

The student policy is part of the experimental condition and should be
controlled or explicitly manipulated.

### Teacher Policy

The rules, instructions, model configuration, information boundaries, tools,
and decision procedures governing teacher behavior.

The teacher policy determines how the teacher uses available evidence to
produce teacher feedback.

---

## 3. Context, Memory, and Student Representation

### Context

Information made available to a model for a particular inference or sequence
of related inferences.

Context may include system instructions, task information, student attempts,
teacher feedback, tool results, retrieved information, and other permitted
state.

Context should not be used as a synonym for persistent memory.

### Context Compression

A mechanism for reducing, selecting, summarizing, or otherwise transforming
prior interaction information supplied to a model so that relevant information
can be retained within practical context and attention limits.

Context compression normally affects working context or current-episode
context. It does **not** replace the authoritative experimental trace.

For example, the complete interaction history may remain on disk in the
experimental trace while a smaller summary of relevant prior interaction is
provided to a model.

A compressed representation becomes persistent memory only when it is
deliberately retained across teaching episodes and permitted to influence
future behavior.

### Current-Episode Context

Information retained or reconstructed for use within the current teaching
episode.

It may include:

- the task;
- student attempts;
- test results;
- prior teacher feedback from the same episode;
- tool results; and
- other information permitted by the experimental condition.

Current-episode context does not become persistent memory merely because it is
available across multiple feedback rounds.

### Exercise Taxonomy

A structured classification of tasks according to characteristics useful for
teaching, analysis, or experimental control.

Possible attributes include:

- programming concepts;
- required skills;
- difficulty;
- bug or error category;
- prerequisite concepts; and
- other task characteristics.

Exercise taxonomy information may support student profiling, memory retrieval,
stratified evaluation, transfer analysis, and failure analysis.

### Feedback/Outcome Record

A component of PTEM: a per-episode record pairing a description of the
student's error with the teacher feedback given and the objective outcome that
followed. It must not contain corrected programs, golden solutions, or
answer-equivalent code.

### Generalized Teaching Lesson

A component of PTEM: a short statement distilled from multiple feedback/outcome
records about which kinds of feedback appeared to help, or not, for kinds of
errors. It must not contain task-specific answers or code.

### Persistent Memory

Information retained across teaching episode boundaries and permitted to
influence later behavior of an agent.

Persistent memory is distinguished from:

- working context;
- current-episode context;
- experimental traces;
- logs; and
- other persistently stored research artifacts that are not made available to
  an agent for future decision-making.

Persistence on disk alone does not make information agent memory.

### Persistent Student Memory

Information derived from prior student experience that persists across
teaching episodes and is permitted to influence the student's behavior in
later episodes.

Possible contents include permitted abstractions of:

- prior teacher feedback;
- prior errors;
- exercise history;
- demonstrated skills;
- repair outcomes; and
- generalized lessons.

Persistent student memory is disabled when the experiment requires a
fixed/controlled student without cross-episode adaptation.

### Persistent Teacher Experience Memory (PTEM)

Information derived from prior teaching interactions or teaching outcomes that
persists across teaching episodes and is permitted to influence future teacher
behavior. Abbreviated PTEM.

Possible contents include:

- generalized lessons about effective feedback;
- feedback strategies and observed outcomes;
- relevant patterns of student difficulty;
- student appraisals of prior feedback, when an experimental condition
  explicitly enables them (not a component in primary A1);
- abstractions of successful or unsuccessful teaching approaches; and
- other teaching experience allowed by the experimental condition.

PTEM should represent **teaching experience**,
not function as a repository of corrected programs, golden solutions, or other
information that would improperly disclose task answers.

Creating or updating PTEM is part of **Learn**.
Retrieving and applying that memory during a later teaching episode is part of
**Do**.

### Student Profile

A structured representation of estimated characteristics of a student that may
be relevant to teaching.

A student profile may contain estimates of:

- demonstrated skills;
- apparent knowledge gaps;
- prior task experience;
- recurring error patterns;
- proficiency by concept; or
- other permitted learner characteristics.

A student profile is a representation used by the teacher. It is **not
inherently PTEM**.

### Student Profiling

The process of constructing or updating a student profile from permitted
evidence.

Student profiling is best treated as a teacher-side representation or tool
whose effect can be manipulated independently from PTEM.

Student profiling is scientifically informative when an experiment contains
distinguishable students and/or students that change over time. It is not an
A1 factor, because A1 uses one fixed, non-adapting student (see
`docs/design/ROADMAP.md`).

### Student-State Estimate

An estimate of the student's relevant knowledge, understanding, difficulty, or
other state at a particular point in time.

A student-state estimate may contribute to a student profile but can also be
temporary and specific to the current teaching episode.

### Working Context

The information supplied to a model for a particular inference call or short
sequence of calls.

Working context may be assembled from current-episode context, retrieved
persistent memory, system instructions, tool outputs, profiles, or other
permitted information.

It is bounded by practical model context and attention constraints and may
therefore use context compression or selective retrieval.

---

## 4. Experimental Records and System Infrastructure

### Experimental Trace

The authoritative observable research record of an experimental execution.

The experimental trace should contain sufficient information to reconstruct
and analyze what happened, including relevant configurations, inputs, outputs,
actions, tool calls, feedback, test outcomes, timing, resource use, and errors.

The experimental trace should be persisted independently from agent memory.

Information in the experimental trace does **not** become persistent memory
merely because it is stored. An agent may use trace-derived information in a
later teaching episode only when the experimental condition explicitly permits
that information to be transformed into or retrieved as persistent memory.

### Harness

The software and control structure surrounding the models that coordinates the
Tagent experiment.

The Tagent harness may be responsible for:

- configuring experimental conditions;
- invoking teacher and student models;
- presenting tasks;
- managing teaching episodes and feedback rounds;
- controlling information boundaries;
- executing tests;
- invoking tools;
- applying the Gatekeeper;
- managing persistent memory;
- enforcing stopping and retry rules;
- recording experimental traces and logs; and
- collecting evaluation metrics.

The harness should make experimental behavior explicit, reproducible, and
inspectable.

Claude Code and related software-engineering practices may be used to help
Andrew and François build, test, review, and maintain the harness, but Claude
Code itself is not the Tagent harness.

### Logs

Operational records produced while the system runs.

Logs primarily support:

- debugging;
- monitoring;
- failure diagnosis;
- infrastructure operation; and
- development.

Logs may overlap with information contained in the experimental trace, but the
two concepts have different purposes.

The **experimental trace** is the research record needed to reconstruct and
analyze an experiment. **Logs** are primarily operational and diagnostic.

Neither becomes agent persistent memory merely because it is stored.

---

## 5. Data Partitioning and Experimental Isolation

### Data Split

A documented partition of available tasks or examples into subsets with
different permitted roles in development, optimization, memory formation, and
evaluation.

Tagent should maintain explicit separation between data used to develop or
improve the system and data used to estimate final generalization performance.

Splits should account for task provenance, similarity, exercise taxonomy, and
other grouping factors that could allow information to leak across
partitions.

### Dev Set

Examples used for system development and intermediate evaluation.

The Dev set may be used for activities such as:

- debugging;
- architecture selection;
- prompt or policy selection;
- hyperparameter selection;
- metric development;
- exploratory experiments; and
- comparison of candidate system configurations.

Repeated decisions based on Dev results make the Dev set part of the
development process rather than an unbiased final evaluation set.

### Evaluation Contamination

A condition in which information from evaluation examples improperly
influences the system, its configuration, its persistent memory, or later
evaluation behavior, causing measured performance to overstate valid
generalization.

Contamination may occur through:

- prompts;
- persistent memory;
- student profiles;
- optimization;
- model or architecture selection;
- repeated inspection of Test results;
- retrieval;
- traces; or
- other adaptive state.

Evaluation contamination must be prevented or explicitly incorporated into the
experimental condition and reported.

### Test Set

Held-out examples reserved for final evaluation of a configuration selected
without reference to Test outcomes.

Test examples and outcomes should not be used to optimize prompts, policies,
models, memory mechanisms, hyperparameters, or architectural choices.

Because Tagent explicitly studies persistent memory, the experimental protocol
must also specify whether information produced during one Test teaching episode
may affect another Test teaching episode.

By default, Test episodes should remain isolated unless cross-episode
adaptation during evaluation is itself the experimental treatment being
studied.

### Units of Data and Analysis

The A1 design distinguishes these levels (`TEST_PLAN.md` Sections 3, 4, 9):

```text
underlying programming problem
  └── task (the problem as presented)
        └── source submission (where the dataset provides one)
              └── fixed faulty starting program
                    └── teaching episode, run once per condition per repetition
```

- **Underlying programming problem** — the programming problem identified by
  provenance. Several tasks, source submissions, and starting programs may
  share one problem. It is the unit for problem-grouped Train/Dev/Test splits
  and a likely clustering level in analysis.
- **Source submission** — an original artifact from a dataset, such as a
  student's faulty program, retained with its provenance. It is not itself an
  experimental case.
- **Fixed faulty starting program** — the frozen faulty program from which a
  teaching episode begins, identical across conditions (`TEST_PLAN.md`
  Section 4.1). It is either an eligible source submission or a failed
  attempt generated once and then frozen.
- **Repetition (sample)** — one of several independent teaching episodes run
  for the same fixed faulty starting program under the same condition.
  Repetitions characterize stochastic variation; they are not additional
  problems.
- **Memory snapshot** — the frozen, versioned PTEM state built from Train
  episodes. Its identifier is recorded in every Test trace.

### Train Set

Examples permitted for procedures that learn, fit, optimize, or otherwise
modify a system using data.

Depending on the experiment, Train examples may be used for:

- DSPy or other program optimization;
- fitting or learning procedures;
- demonstrations;
- development of retrieval mechanisms; or
- permitted formation of persistent memory.

Use of the Train set must be distinguished from the Tagent **Learn** loop. For
example, DSPy optimization of a teacher program during system development and
PTEM accumulated during Tagent teaching episodes are different learning
mechanisms and should not be conflated.

---

## 6. Do, Learn, and Evolve

### Do

The loop responsible for performing the current task or teaching episode.

Typical Tagent Do actions include:

- observe current evidence;
- reason about the teaching situation;
- retrieve permitted information;
- search over alternatives when enabled;
- use approved tools;
- generate or select teacher feedback;
- verify proposed feedback;
- act by providing accepted feedback;
- test the student's next attempt;
- record observable outcomes; and
- repeat or stop according to the protocol.

Retrieving PTEM and applying it to a current teaching episode is part of
**Do**, even though the information being retrieved was created through Learn.

### Learn

The loop responsible for using experience to improve behavior in future
teaching episodes.

Typical Tagent Learn actions include:

- reflect on teaching outcomes;
- appraise feedback effectiveness;
- distill useful experience;
- remember permitted lessons; and
- use accumulated experience to improve future performance.

Creating or updating PTEM or persistent student
memory is part of Learn.

A crucial distinction is:

> **Learn creates or updates reusable experience; Do retrieves and applies it.**

### Evolve

The loop responsible for changing the architecture or capabilities of the
agentic system itself over a longer timescale.

Potential Evolve actions include:

- modifying prompts, policies, tools, or workflows;
- optimizing system configurations;
- redesigning architecture; and
- enabling controlled self-improvement.

Evolve is part of the broader Tagent conceptual framework but is **not
currently planned as an implemented experimental loop for A1–B2**.

Researcher-directed changes made by Andrew and François during development do
not constitute an implemented Evolve loop.

---

## 7. Experimental Conditions and Adaptation

### Adaptation

A systematic change in behavior resulting from information, experience, or
state accumulated over time.

Adaptation may occur:

- within a teaching episode;
- across teaching episodes;
- on the teacher side;
- on the student side; or
- through later system-level evolution.

Tagent experiments must identify which forms of adaptation are permitted and
which are held fixed.

### Student Persistent Adaptation

Cross-episode change in student behavior enabled by persistent student memory
or another explicitly defined mechanism that carries student experience
forward.

This is distinct from a student revising its solution within the current
teaching episode after receiving teacher feedback.

### Teacher Persistent Adaptation

Cross-episode change in teacher behavior enabled by PTEM or another explicitly
defined mechanism that carries teaching experience forward.

Teacher persistent adaptation should not be inferred merely because a teacher
responds differently to different current student attempts.

---

## 8. Evaluation Concepts

### Ablation

An experiment that removes, disables, substitutes, or varies a component while
holding relevant alternatives sufficiently constant to estimate that
component's contribution.

Examples include:

- PTEM Off vs. On;
- individual memory components;
- student profiling Off vs. On;
- search or reflection Off vs. On;
- different LLMs; or
- individual tools.

### Compute Budget

The permitted amount of inference-time computation or related resources for an
experimental condition.

A compute budget may constrain or measure:

- model calls;
- tokens;
- candidate generations;
- tool calls;
- search;
- reflection steps;
- retries; or
- other computational work.

Compute budget should be controlled or explicitly reported when differences
could explain performance differences between conditions.

### Evaluation

The process of measuring system behavior against defined criteria.

Tagent evaluation may combine:

- executable correctness tests;
- experimental metrics;
- failure analysis;
- LLM-based evaluation where appropriate; and
- human evaluation.

Objective executable tests should be preferred for program correctness when
available.

### Golden Solution

A known correct reference solution to a task.

Golden solutions may support grading, controlled analysis, Gatekeeper
judgments, or approved teacher-side tools in later scenarios, but access must
be governed carefully because they create a substantial solution leakage risk.

The A1 teacher does not receive golden solutions, golden repairs, or tools that
expose or analyze them (see `TEST_PLAN.md` Section 5.2).

### Human Evaluation

Evaluation performed by human participants or raters.

For Tagent, human evaluation may assess qualities such as:

- helpfulness;
- clarity;
- relevance;
- preference;
- pedagogical appropriateness; and
- perceived solution leakage.

Human evaluation complements rather than replaces executable correctness
testing.

### LLM Judge / LLM Evaluator

A language model used to evaluate an output or interaction according to
specified criteria.

Potential Tagent uses include assessing feedback quality or detecting solution
leakage when deterministic evaluation is unavailable.

LLM-based judgments are measurements produced by another model and should not
be treated as infallible ground truth.

### Placebo Memory

A control in which the teacher receives memory matched in size and format to
real PTEM but deliberately unrelated to the current task. It distinguishes the
value of relevant experience from the effect of additional context, tokens, or
generic advice.

### Value of Teaching

The incremental improvement attributable to substantive teacher feedback
relative to an appropriate control, such as the minimal-feedback control.

For example, comparing a no-memory teacher with a minimal-feedback control can
help estimate whether substantive teaching itself improves student
performance.

---

## 9. Metrics

Tagent currently uses a *multi-metric evaluation objective* rather than a
single scalar optimization target.

The relevant metrics may change by research question. Quality, cost, latency,
and other measures should ordinarily remain separately visible rather than
being combined prematurely.

If a later experiment requires a composite objective, the researchers may
define an explicit weighting method. One possible approach is the Analytic
Hierarchy Process (AHP), potentially using DecisionFace, to establish
priorities among the selected metrics.

### Cost

The monetary or computational resources consumed by a defined operation,
teaching episode, or experimental condition.

Cost should be reported when competing approaches consume meaningfully
different resources.

### Feedback Quality

The degree to which teacher feedback satisfies defined pedagogical or
task-specific criteria.

Possible dimensions include:

- correctness;
- relevance;
- clarity;
- helpfulness;
- specificity;
- appropriateness; and
- avoidance of solution leakage.

### Latency

Elapsed time required for a defined operation.

Latency may be measured for:

- an individual model call;
- tool execution;
- generation and verification of teacher feedback;
- a feedback round;
- a teaching episode; or
- an entire experimental run.

Latency should be defined at the level relevant to the comparison being made.

### pass@k

The probability or estimated fraction of tasks for which at least one of `k`
independently sampled attempts succeeds.

pass@k is useful when multiple candidate attempts are independently generated
for a task.

It should not be interpreted as equivalent to sequential feedback rounds in a
teaching interaction.

### pass^k

The probability or estimated fraction of tasks for which **all** of `k`
independently sampled attempts succeed.

pass^k therefore emphasizes reliability or consistency rather than whether at
least one successful sample can be obtained.

As with pass@k, its use requires an experimental protocol based on repeated
sampling and should not be conflated with sequential teaching attempts.

### Repair Success

Whether the student ultimately produces a program satisfying the defined
correctness criterion within the permitted teaching episode.

Repair success may be binary for an individual episode and aggregated into a
success rate across tasks or trials.

### Rounds to Pass

The number of feedback rounds required before the student first satisfies the
defined correctness criterion.

Rounds to pass measures teaching efficiency in the interaction dimension but
should be interpreted together with repair success, cost, latency, and other
relevant measures.

Rounds to pass among successful episodes conditions on success, so it can
differ across conditions merely because different episodes succeed.
Success-by-round curves are the preferred comparison.

---

## 10. Failure Modes, Causes, and Remedies

### Agent-Action Failure

A failure produced by an agent's attempted action, such as an invalid tool
request, malformed output, unsuccessful command, or other recoverable action
error.

When appropriate, the harness may expose a structured representation of the
failure to the responsible agent and allow it to attempt recovery within
defined retry, time, and compute budgets.

Agent-action recovery is distinct from infrastructure failure retries, which
the harness handles without involving the agent's reasoning.

The failure and recovery attempt should remain observable in the experimental
trace.

### Ceiling Effect

A condition in which the student is sufficiently capable that it succeeds on
most tasks without meaningful teacher assistance.

A ceiling effect can make it difficult to measure the value of teaching or the
effect of PTEM.

Potential remedies include selecting appropriately difficult tasks, using a
less capable student model, or otherwise controlling student capability in a
scientifically defensible way.

### Evaluation Contamination

See **evaluation contamination** in Section 5.

### Infrastructure Failure

A failure of supporting infrastructure rather than the intended reasoning or
teaching process.

Examples include:

- API timeouts;
- unavailable model providers;
- transient network failures;
- execution-environment failures; and
- orchestration failures.

Infrastructure failures should be distinguished from agent failures and
teaching outcomes. Retry and recovery policies should be explicit and traced.

### Solution Leakage

Disclosure of information that allows the student to obtain the answer in a
way that defeats the intended teaching process.

Examples may include:

- directly providing corrected code;
- revealing a golden solution;
- supplying an answer-equivalent transformation;
- exposing prohibited test information; or
- retrieving task-specific answers from persistent memory.

The exact leakage boundary must be operationalized by the experimental
protocol.

### Gatekeeper

The component that checks proposed teacher feedback against the
solution-disclosure policy before the feedback reaches the student.

In A1 the Gatekeeper is narrowly scoped to that check. It is not a general
pedagogical critic, does not improve the feedback, and does not act as another
teacher. It accepts the feedback or rejects it and requires the teacher to
regenerate within a bounded cap and an explicit exhaustion rule.

The Gatekeeper may use privileged information, such as a golden solution,
internally if the protocol permits. It must not transmit privileged solution
information to the teacher or student, including through rejection messages.

Gatekeeper decisions and regeneration attempts are recorded in the
experimental trace. The Gatekeeper reduces but does not eliminate solution
leakage; its false-acceptance and false-rejection behavior should be evaluated
where measurable.

Its implementation, golden-solution use, regeneration cap, exhaustion
behavior, and the exact disclosure rubric are open (`TEST_PLAN.md` Section 14).
Formerly called the leakage gate.

---

## 11. Terminology Relationships

Several distinctions are especially important to the Tagent experimental
design:

```text
stored on disk                               ≠  persistent memory
experimental trace                           ≠  agent memory
current-episode context                      ≠  persistent memory
context compression                          ≠  trace deletion
student profile                              ≠  persistent teacher experience memory (PTEM)
student revision within an episode           ≠  student persistent adaptation
teacher response to current evidence         ≠  teacher persistent adaptation
DSPy/system optimization during development  ≠  Tagent's experimental Learn loop
no-memory teacher                            ≠  teacher with no context
fixed/controlled student                     ≠  deterministic student
task / problem identity                      ≠  fixed faulty starting program
fixed faulty starting program                ≠  repetition (sample)
```

Two positive relationships are equally important:

```
Learn  =  create/update reusable experience
Do     =  apply available information to the current episode
```

A useful information-flow model is:

```
complete experimental trace
        │
        ├── selected / compressed ──► working or current-episode context
        │
        └── distilled, if permitted ─► persistent experience memory (PTEM)

```

The experimental trace remains the authoritative research record. Context and
persistent memory are controlled views or transformations of information made
available to agents for particular purposes.
