# Cycle 2 iteration 5 completion

Artifacts: `experiments/runs/cycle2-iteration05-pair-v1/`. Source copies, executable
captures, requests, raw responses, timings, frozen predictions and scores retained.
Four gemma3:4b calls: two smoke requests passed, then both diagnoses completed under
the predeclared deadline. First two smoke wall times were 6.30s and 4.04s. The model
inventory digest observed after the run matched the frozen before digest. This is
short-run readiness only, not proof that prior sleep/runtime issues are resolved.

Origin accuracy: **1/2**, denominator all two assigned development cases. Both answers
had valid evidence references, but reference validity is not explanation support.
Upstream-data case: correctly named producer, explanation only an introductory sentence.
Downstream-predicate case: incorrectly named producer despite visible valid quantity 2,
inverted `< 0` validator and a requirement for positive quantities. Its explanation
contradicts the observed `validator_accepted: false` and confuses producing input with
causing a defect. No remedy or human-efficiency endpoint was evaluated.

Important design confound: the system instruction says “Distinguish producer origin
from validator detection,” which asymmetrically primes the component roles. This was
frozen and is not corrected retrospectively. Therefore these results cannot isolate
model reasoning capacity from prompt bias. Follow-up must use role-neutral wording
and a versioned matched comparison; no selective retry or relabeling.

Validation: **79 focused tests passed in 0.23s** (executable pair, snapshot, envelope,
deadline). The new live runner was exercised end-to-end, but needs mocked transport
tests for fail-stop and freeze-before-scoring behavior before larger runs. No VM start
or previous-result modifications. Small synthetic cases are not external confirmation.

Next: predeclare role-neutral prompt comparison on the exact same frozen packets,
and add a compact requirement/predicate/observed-value reasoning format without
supplying the answer. Keep these as separate changes, use both cases, and preserve
baseline outputs. Add runner failure-path tests. Do not scale case count until this
mechanism is better understood; model-size comparison remains a separate factor.
