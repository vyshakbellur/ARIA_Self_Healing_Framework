# Bounded investigation iteration: implemented, inference blocked

## Evidence and scope

The previous 0/8 development result is unchanged. We have not established its
cause. Schema visibility is a hypothesis: v1 passed a schema to the decoder but
did not include that schema text in the prompt. The candidate diagnostic compares
known checkout/pricing/null answers with and without explicit schema text, then
replays four full-context inputs only if all explicit-schema controls pass.
These are development controls, not operational RCA cases.

Ollama listens on 127.0.0.1:11434 but /api/ps, /api/tags and /api/version timed out.
An /api/version probe outside the sandbox also timed out. The attempted diagnostic
failed at /api/tags before any inference request. Its source/spec and zero-call
failure status are preserved in `experiments/runs/incident-interface-diagnostic-v1`.
No server restart or process termination was performed; restart approval was
requested because other local model workloads may be affected. VM remains stopped.

## Implemented workflow

`aria/investigation/bounded_workflow.py` introduces a bounded read-only tool loop:
initial supplied architecture/baseline/incident metrics, then targeted source,
deployment or service signal retrieval. No shell, external retrieval, code
execution or remediation tool is available. Existing packets are copied, not edited.

The diagnosis distinguishes healthy/incident/unknown, visible failure locations,
suspected origin, suspected commit, mechanism, counterevidence, next check,
proposed mitigation, verification and risks. It checks retrieved-reference
existence, observed-error contradictions to healthy claims, no-event commit
attribution and input/check budgets. Exhaustion does not invent a diagnosis.
Evidence IDs remain coarse packet references; this is not fine-grained claim
entailment, prompt-injection resistance, or mitigation-safety verification.

`scripts/run_bounded_incident_replay.py` prepares exact input/source artifacts;
execution requires three passing explicit interface controls. It allows four
read-only checks plus final response per case (maximum twenty model calls across
four cases), records messages/raw responses, retains errors and scores after
inference using separately loaded evaluator truth. Healthy and unknown are not
interchangeable correct answers. This workflow changes prompt, interface and tool
budget together, so its comparison with v1 is not an isolated causal effect.

Preparation artifacts are in `experiments/runs/bounded-incident-preparation-v1`;
zero model calls. A later scoring fix was added after this preparation snapshot;
create a NEW output directory for execution, do not overwrite the snapshot.

## Test gates

Final full suite: **245 passed, 1 skipped** (33.98 seconds). Fourteen new workflow
tests pass. No inference calls completed in this iteration.

Tests cover tool allowlisting, unknown services, missing code, unobserved citations,
healthy/unknown distinction, no-data and error contradictions, unsupported commit
attribution, evidence and check budgets, packet immutability, and preservation of
untrusted source as data. The client is scripted in unit tests; passing those tests
does not demonstrate model reasoning or instruction-injection resistance.

After Ollama recovery, run the diagnostic into a new directory. If the controls
fail, fix the interface before RCA inference. If they pass, complete the four
development replays, review mechanism and business-invariant preservation, then
design a separate held-out comparison. Do not claim improvement before these runs.
No new efficacy, model-size, developer time-saving, or publication-readiness claim.
