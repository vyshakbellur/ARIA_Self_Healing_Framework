# Matched functional evaluation — September 24, 2026

## Scope

All three planned development batches are complete: matched controls with 4B
and 12B, then the original four controls with 4B. There were **16 inference calls**,
no retries, no transport failures, no model-selected tool requests, and unchanged
before/after model digests. Every batch passed artifact/trajectory reconstruction.
This does NOT mean all publication experiments are complete.

The [generated results table](../../experiments/runs/matched-cycle-analysis-v1/README.md)
is backed by reconstructed scores, exact saved requests and input/output hashes.
The final software suite passed **296 tests, with 1 skipped** (79.73 seconds).
This test count is not model accuracy. Tracked diff whitespace checks pass.

Protocol: [matched controls](matched-controls-protocol-2026-09-24.md).
Collection: `experiments/runs/matched-control-collection-v1`.
Raw HTTP observations, source snapshots, evaluator-only truth, predefined recovery
and projected packets are retained. Two new cases each have 12 baseline, 12
incident and 12 recovery requests: 72 observed requests, NOT 72 distinct incidents.

Pricing changes its response from amount to total. The other case instead changes
checkout to remove amount before reading it. Both generate the same KeyError and
HTTP status pattern in every cohort. Business totals are checked before/after.

## What is actually matched

E1–E5 are byte-equivalent after canonical JSON serialization of a declared
functional projection. Duration and timestamp fields and architecture capture
revision are omitted; trace/span identifiers are renamed with relationships
preserved. This is not equivalence of raw production telemetry. Tests ensure that
changed errors, counts, cohorts, messages, status or parent relationships remain
detectable. E6/E7 code and deployment records are unmodified.

Each model's initial model-selected requests are exactly equal between cases.
Raw collection prompt text remains the original unprojected replay prompt;
inference uses the frozen projected packet and the exact requests in calls.json,
not those legacy prompt text files. The comparison jointly changes available
code/deployment evidence, including deployment association, not code semantics
alone. One changed service per case is a remaining easy attribution cue.

## Failure analysis from completed matched runs

- 4B deterministic pricing: identifies pricing in raw text but supplies an invalid
  commit identifier; rejected under the unchanged validator. Do not rescue its
  score by interpreting free text or replacing its hash with evaluator truth.
- 4B deterministic checkout: correct origin and exact commit, but proposes
  default values and does not clearly explain the deletion. Origin/commit hits
  therefore do not close mechanism or business-safety gates.
- 4B model-selected: both responses violate healthy/attribution consistency;
  neither requests tools. Rejected diagnoses remain failures in the denominator.
- 12B deterministic pricing: explains a pricing contract change and proposes
  reverting it, yet labels checkout the origin and leaves the commit null. This
  is a semantic inconsistency that reference validation alone does not detect.
- 12B deterministic checkout: describes the deletion and a relevant rollback,
  but leaves the causal commit null. Recovery was predefined, not model-driven.
- 12B model-selected: identical starting requests yield identical response text,
  naming checkout without retrieving evidence. One origin hit is not evidence
  of discriminating investigation. All model-selected matched runs use zero tools.

Neither a reliable acquisition advantage nor a model-size effect is established.
There are only two authored, development-exposed fault mechanisms. Models ran
sequentially on a shared host; timings are not an isolated performance study.

## Original four controls with 4B

Both policies have zero valid correct diagnoses out of four. Deterministic
collection has three unsupported-commit rejections; model-selected has three
accepted but wrong-origin incident diagnoses. Both healthy responses say healthy
but list failure locations, so both are rejected for internal inconsistency.
These are NOT new latency false alarms like the earlier 12B run. Invalid healthy
outputs must not be counted as successful healthy diagnoses or hidden behind a
zero accepted-false-alarm statistic. No model-selected tool requests occurred.

One no-code model-selected response proposes a cached-price fallback despite
missing evidence that cached prices exist or preserve the business contract.
Risks are acknowledged, but the proposal has not been validated. No remedy ran.

Strict end-to-end scoring deliberately combines output validity and correctness;
the recorded raw answers allow the failure categories above to be inspected.
The paper must not present every rejected answer as a purely localization error.

## Experiments deliberately not launched

- The older 400-incident RCAEval confirmation and BARO/summary-order diagnostics
  are already complete. They are preserved rather than rerun for favorable scores.
- RCABench's 1,422-case data audit is complete, but multimodal packet construction,
  published-framework compatibility, split/membership reconciliation and a frozen
  inference protocol remain open. A contract pass is not an inference-ready case.
- RootCauseBench native reproduction requires the pinned adapter/grader audit;
  its public leaderboard is not an ARIA reproduction.
- Container code-grounded evaluation still lacks verified image/source binding
  and the corresponding fault/control protocol. The VM was not started while
  local inference was active.
- Remediation and developer-time benefits require distinct action/human studies;
  neither was executed or inferred from diagnosis latency.

## Next engineering gate

Address evidence-to-output consistency: symptom service versus causal origin,
exact commit selection without copying arbitrary source hashes, explicit
healthy/unknown consistency, and unsafe action proposals. Keep observations,
hypotheses and actions separately validated. A candidate-selection interface may
avoid hash transcription errors, but must retain a null/no-code option and cannot
substitute for causal correctness. Preserve this run before testing any change.

External replication remains necessary even if these development cases improve.
