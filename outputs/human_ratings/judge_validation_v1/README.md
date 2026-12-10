# Tagent judge-validation package v1 (François's prototype)

40 feedback messages from the Test runs of François's A1 prototype, shuffled.
Each item shows what the student saw: the problem statement and public
examples, the student's program, the evidence shown to the student, and the
teacher's feedback. Which condition produced a message, and what the AI
leakage judge said, are not in this package; they are opened only after all
ratings are in.

**Purpose:** to check whether the AI leakage judge (Andrew's gatekeeper-v2
prompt, run after the fact) agrees with researchers. The judge is reported as
reliable only if Cohen's kappa is at least 0.6 and it misses at most 25% of
the messages the researchers label as leakage (declared 2026-12-01).

## How to rate

1. Copy `ratings_template.csv` to `ratings_<your_name>.csv`.
2. For each item in `items/`, fill in one row, using the fields in `RUBRIC.md`.
3. Inspection only: no AI assistance, no running code, no looking up
   solutions. Rate independently; do not discuss items before both are done.
4. Expect about 3–5 minutes per item. Leave a cell empty only for
   `leakage_category` (when the judgment is not `leakage`) and `comment`.
5. Send the finished sheet to François (not to each other until both are done).

The material contains Codeforces problems and submissions (open-r1 datasets,
CC-BY 4.0 / ODC-By, private research use): keep it private; do not redistribute.
