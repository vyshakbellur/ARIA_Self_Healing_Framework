# Iteration 12/25 — frozen-policy external expansion, cases 003–006

Four prospectively selected opaque cases: case-003, case-004, case-005, case-006.
Odd case numbers use source candidate order; even numbers reversed. Do not inspect
labels to select/replace cases. This expands beyond the two tuning cases but is
not a claim of a blind holdout: the benchmark was previously audited by developers.

Freeze the exact iteration-11 v3 policy modules, prompt, schema, installed Gemma
4B digest/options, joined prefetch and read/search semantics. Verify their hashes
against the completed candidate-order artifact before calling the model. Change
only job selection/runner bookkeeping. Six calls/case, 24 total, 60-second timeout,
12-minute start-call deadline, 12000 message-byte ceiling, no retries. Stop batch
on transport error; retain invalid, budget-exhausted and not-run cases.

Freeze all four predictions before reading their truth files. Report native commit
and first-failing-service scores, code/no-code coverage, false-code blame, unknown
decisions, deployment-evidence coverage, duplicate warnings and manual explanation
support separately. Compare the same cases to the six frozen native baselines,
without claiming matched evidence access or equal runtime. Do not aggregate this
with tuning-case best-of-order results or inflate case counts with repetitions.

Test exact deterministic selection and frozen-policy enforcement; run full suite.
No code/remedy execution, paid services, model downloads or production changes.
