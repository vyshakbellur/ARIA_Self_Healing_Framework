# Iteration 20: external expansion yields three diagnoses and one interaction failure

The four IDs were selected in iteration19 before this batch's truth inspection.
Exposure checks examined25 recorded trajectory/call/prediction files and64 request
ledger entries; no target matches were found. All36 benchmark cases nevertheless
have earlier developer/deterministic exposure. This is an adapted external development
expansion, not pristine heldout data, canonical Harbor execution or live full-repo repair.

Frozen artifacts: `experiments/runs/cycle4-iteration20-external-v1/`. Selection,
visible catalogs/hashes, exact prompt/schema/tool, budgets and runner/adapter source
were saved before calls. All four predictions were frozen before evaluator truth
was read. Original iteration12 outputs remain unchanged.

| Case | Outcome | Native primary | Exact cause/commit | First-failing-service field | API calls | USD estimate |
|---|---|---|---|---|---:|---:|
| 007 | Regional dependency diagnosis | Pass | Correct no-code | Incorrect field value | 5 | 0.083184 |
| 008 | Per-record config fanout diagnosis | Pass | Correct full SHA | Correct | 5 | 0.091840 |
| 009 | Missing-table code/schema diagnosis | Pass | Correct full SHA | Correct | 4 | 0.053473 |
| 010 | Five tool calls requested; harness abort | No final | No diagnosis | No diagnosis | 1 | 0.004553 |

Report3/4 end-to-end completed correct primary selections, not100% success. Among
completed reports3/3 match the primary truth; both denominators must remain visible.
The native primary score is largely commit selection and does not establish correct
service fields, explanation, complete evidence or safe remediation. No ARIA policy
advantage was evaluated in this ordinary-only batch.

## Per-output analysis

007: attributes S3-region degradation rather than blaming a nearby media flag or
deployment. Independent catalog and media S3 failures support this; downstream
frontend impact and unaffected checkout are distinguished. Proposed cache/replica
diversion is conditional on consistency and routing, with bounded retry guidance.
However, first_failing_service contains an external causal-origin description
instead of the canonical `mediaservice` ID. This is a real field/ontology mismatch,
not an incorrect overall regional diagnosis. Blast-radius entries include prose and
origin/explanatory text. Native action equality fails against `failover`, although
the prose proposes conditional failover. No actual failover or safety outcome tested.

008: correctly identifies the commit moving config.Get from once per batch into
the record loop, combines deployment timing with request-rate/batch-latency/data-lag
changes, and proposes a scoped transformer rollback. Crucially, it notes that sampled
config.Get children are9–11ms despite a2380ms failing batch, so they do not prove
whether saturation or accumulated per-record work dominated. It does not fabricate
long child latencies. Service and full SHA match truth. Action prose semantically
matches rollback but not the native literal category; blast-radius strings likewise
mix service IDs and explanations. Those scores must not be silently repaired.

009: correctly identifies a new endpoint querying a missing table and distinguishes
that from proof of whether a migration was omitted, failed or targeted incorrectly.
It suggests immediate rollback/endpoint suppression and a reviewed migration before
reenabling. The canonical remedy is roll-forward: this is more than a simple string
format mismatch, because the response orders alternative mitigations differently.
There is no live database/app replay here to establish which proposed operation is
safe or preferable. Retain that uncertainty, not an invented repair-success score.
The cited early palette-change range was checked in the original untruncated source
and is valid; do not confuse it with a separate later palette commit.

010: the first response requested five valid-looking evidence reads despite the
three-per-turn instruction. Existing runner aborted before executing any, leaving
no final diagnosis. Classify as tool-protocol noncompliance plus brittle harness
termination, not failed causal reasoning. No retry in this batch. The initial alert
was available, but none of the five requested reads were delivered. Native score
is null rather than a fabricated wrong root-cause answer.

## Evidence and harness checks

All23 explicit filename/offset ranges parsed from the three evidence lists were
delivered. This parser does not automatically check every secondary shorthand range
or semantic entailment. Manual review distinguishes plausible interpretations and
unsupported stronger conclusions above. All returned text matches immutable raw
bytes after UTF-8 decoding. Initial delivery-audit v1 used read_text, which normalized
CRLF in CSV files and falsely flagged cases007/008. Preserve that original failed
audit and its source. Corrected v2 decodes raw bytes consistently with the adapter;
a CRLF/Unicode regression test passes. No input, model output or native score changed.
This was an audit implementation error, not model evidence corruption.

Cases007/008 were context-forced to final;009 finalized while tools were still
available. Thus the prior all-local context-censoring result cannot be generalized
to every external run. Case010 failed before this context limit mattered.

The reusable external runner gained only a validated experiment request-prefix
parameter (old default unchanged); the new orchestrator isolates request IDs and
stops on provider/accounting or budget failures. Grader parameters accept the frozen
selection without modifying native logic. Exposure tests catch prior trajectories
and ledger-only attempts, including unfinished calls.33 adapter/budget tests passed
before calls; full suite642passed1skipped before the final audit regression, and4
focused exposure/audit tests passed after it. Final full regression:643passed1skipped
in24.67s.

Total15 paid requests,0.233050USD estimated. Cumulative estimate1.255052USD,
unchanged0.13USD reserved,3.614948USD remaining from5USD. No new unresolved calls,
no VM, no local inference, no model-directed repair. Testing-strategy, documentation
and official OpenAI documentation guided boundary tests, failure reporting and the
unchanged model/pricing settings.

## Decision for checkpoint21

Review the campaign before spending further. The three completed external cases
again support strong ordinary-agent capability; they do not justify a novel verifier.
Prioritize deterministic recovery from excessive tool requests and a benchmark-
faithful separation of origin, first failing service, downstream impact IDs and
action category/prose. Verify canonical field semantics rather than adapting labels
to answers. Test guardrails offline and preserve case010's original failure. Any
later retry is a new harness-development experiment, not a replacement result or an
independent efficacy observation. Research novelty and publication readiness remain
unproven; incomplete interaction reliability is currently the concrete limitation.
