# Iteration17 — mechanism control implemented; live evaluation incomplete

## Outcome

**No diagnostic-efficacy result.** The first local model request returned HTTP500;
all three remaining jobs were halted without calls. There is no accepted model
answer and no evidence-delivery versus retrieval comparison. Missing answers must
not be reported as0/4 diagnostic accuracy or as absence of false blame.

Protocol: [iteration17](attribution-iteration-17-protocol.md).
Run: `experiments/runs/evidence-mechanism-control-v1`.
Generated [verified table](../../experiments/runs/evidence-mechanism-control-analysis-v2/README.md).
Analysisv1 is retained; v2 displays unavailable diagnosis metrics as not evaluated
instead of the frozen scorer's bookkeeping false values. Predictions are untouched.

## Implementation and checks

Added optional fixed-file packet delivery to the existing indexed investigation
loop; its default path is unchanged. Both authored incidents include the same
first-position formatting decoy and a second validator change. Packet policy reads
complete logs and all commits, without selecting by truth. These small files fit
2048characters each. Same4B model/settings, v3 schema semantics and call/context
limits; delivered evidence and resulting citation choices necessarily differ.

Seven targeted tests passed (three new packet/fixture tests plus four existing
index workflow tests). They check complete unfiltered file delivery, evidence IDs,
label path rejection and unchanged default behavior. Full suite: **408 passed,
1 failed,1 skipped in3126.38seconds**. Failure was an unrelated replay test creating
its initial Git commit with nothing to commit. Read-only inspection found that
failed temporary repository contained only `.git`, while the source fixture still
contained its four files. One targeted diagnostic rerun passed in1.93seconds.
The full suite is NOT recorded as green; why the copied fixture was empty remains
unresolved. No unrelated Git/replay implementation was changed speculatively.

## Runtime failure diagnosis

Call record wall start1790405323.8322802, finish1790406258.4745998: approximately
934.64seconds, exceeding the60second call and720second batch wall limits. There
is no raw model response or completion timing record because HTTP transport raised.
The transport exception closed the batch; all later jobs are explicitly not-run.
This is a wall-time deviation, not a compliant runtime experiment. The guard
prevents accepting/continuing after failure; it cannot force execution during
host suspension or guarantee socket timeout wall behavior across that suspension.

Relevant local server log `/opt/homebrew/var/log/ollama.log` shows model loading at
2026-09-26T02:48:44-04:00 and `timed out waiting for llama-server to start` at03:04:18,
followed by HTTP500. Its request-duration field reports1.4849seconds, inconsistent
with those timestamps and client wall span. Host interruption is plausible but
not proven; no claim that model reasoning caused the failure. Inventory endpoint
remains reachable with all three installed models, but that does not prove inference
is healthy. No model retries or restart occurred this iteration.

All frozen top-level artifacts, synthetic input/evaluator hashes, request body and
prediction-freeze hash verify. The single sent schema reconstructs correctly and
its message fits budget. No response was available to validate or score semantically.

## Next step and scope

Use a separately recorded infrastructure-recovery/replication protocol: inspect
host sleep/runtime health, use a process-scoped idle-sleep inhibitor if available,
and reproduce this exact frozen fixture/settings once in a fresh output directory
only after prerequisites pass. Preserve this failed run. Do not count skipped
automation wakes as iterations, alter hypotheses after seeing outcomes, or broaden
to external efficacy without a usable control. Full-suite instability must remain
visible and be checked separately. Stop at25 total; eight iterations remain.

Testing-strategy guided the label/delivery checks; debugging separated endpoint
failure from diagnosis efficacy; documentation preserves the non-result and test
failure rather than presenting successful implementation as successful evaluation.
