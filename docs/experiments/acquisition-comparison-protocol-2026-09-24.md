# Acquisition comparison: development protocol

Written before inference for `acquisition-comparison-development-v1`.

## Question and scope

Does deterministic evidence collection overcome the observed premature stopping
of a model-selected investigation loop? This is a functional development check
on four already-seen authored cases, not confirmation or a new benchmark.

Use Gemma 3 12B, temperature 0, seed 29, context 16384, output cap 1200 per call,
top-p 1 and top-k 40. Reuse passing model-specific interface controls only if their
saved result hash and model inventory digest match. Save model inventory before
and after this run. Do not start the container VM or any external paid service.

## Matched task and evidence

Both policies receive the same packet for each case, differing from the old packet
ONLY in task text. The task now explicitly evaluates recorded functional failures
and price/response contract violations, not latency. A single duration observation
per cohort cannot justify a performance conclusion. Healthy means no evidenced
functional incident in observed requests, not universal production health.

Both initially have E1 architecture, E2 baseline metrics, E3 incident metrics and
the same diagnosis instructions. Both can access identical E4 logs, E5 traces,
E6 deployment record/diff and E7 source through the existing read-only vocabulary.
There is no access to hidden evaluator truth, case names, recovery observations,
shell, filesystem navigation, or remediation execution in the model messages.

## Policies and trade-off

- **Model-selected:** existing evidence-first loop, allowing up to four checks
  followed by final diagnosis; early finalization is retained as an outcome.
- **Deterministic:** rank services by observed error count (lexical tie-break),
  collect their signals, then one repository-scope deployment record, then source
  for affected services and declared direct callees, stopping at four checks.
  No observed errors means no forced checks. Supply these controller-labeled
  results before one final model call; a request for more checks is budget exhaustion.

This is a deliberately simple baseline. In larger systems, numerous affected
services can consume all checks before code retrieval; its ranking is not claimed
optimal. Missing evidence is retained, not imputed. Coarse evidence IDs remain a
limitation: successful validation does not establish claim-level entailment.

Shared ceilings per case/policy: five model calls, four retrieval checks, 32000
characters per prompt, 80000 cumulative input characters and 6000 generated tokens.
Consumed resources are not forced equal. These are NOT equivalent total token
budgets: exact input-token counts are recorded after inference; character caps
are the enforceable local input limit. Typed decoder, task and inference options
remain common. Compare entire acquisition policies, not a token-isolated treatment.

Order alternates within case pairs: deterministic first in cases 1 and 3,
model-selected first in cases 2 and 4. No retries. Stop further inference after
a transport failure, preserving failed and unrun rows. A new output directory,
source snapshots, input hashes, separated truth and raw request/response capture
precede execution.

## Analysis and stop rule

Report accepted diagnoses, correct originating services, causal-commit hits,
healthy false alarms, non-code commit blame, actual retrievals and inference cost.
Separate evidence acquired from evidence interpreted. Preserve rejected diagnoses
in the denominator. Review proposals for unsupported rollback or invented prices.
Null commit controls are not causal-commit successes. Reconstruct trajectories
offline and generate tables from verified artifacts; do not manually edit scores.

Finish all eight scheduled rows, with exceptions only for operational failure.
Do not tune this run or stop early on favorable accuracy. No confidence interval,
significance, superiority, developer-time-saving or publication-ready claim follows
from four reused cases. The next step depends on the observed acquisition/reasoning
failure split, not whether a result looks positive.

## Input-provenance clarification after inspection

The statement above about case names is too broad: E6 `source_ref` retains opaque
identifiers such as `replay://case-01/deployment`. Scenario-class labels, evaluator
truth and recovery observations are excluded; opaque case identifiers are not.
The same identifiers occur in both treatments. No input was changed after the run
started. Future external adapters must audit identifiers as well as payload fields.

## Subsequent directional-control protocol

After the original eight-row run finished, prepare one separate checkout-origin
contract regression (`case-05`). Checkout incorrectly reads `total` while the
unchanged pricing implementation supplies `amount`; all four cohorts are affected.
Collect three requests per cohort per phase: 12 baseline, 12 incident and 12
predesigned-recovery requests. Verify HTTP status and recovered total=1250 USD,
not merely disappearance of errors. Recovery is evaluator-only. This is a new
authored DEVELOPMENT control, not held-out confirmation or a matched twin of the
EU/mobile-only pricing fault. Do not claim that its differing affected cohorts
isolate origin direction on its own.

Evaluate it once per acquisition policy, preserving the existing task, instructions,
model, options, planner and budgets. Deterministic runs first; single-pair order
does not support latency conclusions. Maximum six calls (one deterministic final,
up to five model-selected calls), no retries. Save results in a separate directory;
do not merge it into the already-finished four-case comparison or tune against it.
