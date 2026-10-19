# Iteration 9: as-of evidence preparation before a diagnosis comparison

Status: planned; no model calls authorized by this file alone. Follow the shared
budget reservation gates and campaign allocation before any later inference.

Question: can both baselines investigate the admitted data fault without future
recovery leakage or a false implication that every built image is deployed?

The existing PilotLibrary calls the image/revision build mapping `deployments`.
That name was tolerable when both recorded images were observed in the mixed run,
but would mislead this data-fault case, in which only the baseline image is running.
Do not change the frozen earlier libraries or scores. Add a versioned view with
separate build_provenance and observed_runtime documents; explain that a build is
not evidence of deployment and a deployment is not evidence of causality.

Use explicit baseline and incident-time data from the admitted capture; omit the
recovery phase, intervention commands, expected outputs, assertion results and
causal phase labels from agent access. Preserve actual timestamps and natural log
messages. Scope requests, spans and logs to observed IDs/windows; preserve resource
identities. State that metric sample timestamps do not make cumulative values
phase-local. Do not expose a false rate estimate.

Test denial of recovery/evaluator content, wrong/ambiguous build bindings, request
and trace preservation, unknown status, bounded pagination and unchanged input
artifacts. Same documents, tools and budget for ordinary/checklist agents. Before
paid execution, freeze the view and confirm every request and runtime mapping
against raw observations. Record the source versions and complete failure path.

Do not call this filtering or naming correction ARIA novelty. It is a prerequisite
for a fair test of attribution, and may help both comparators equally. If suitable
evidence cannot be supplied within the bound, record that limitation instead of
silently truncating or providing the evaluator's answer.
