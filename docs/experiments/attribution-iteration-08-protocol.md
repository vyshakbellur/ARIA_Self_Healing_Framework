# Iteration 8/25 — first adapted external development pilot

Population fixed before inference: RootCauseBench opaque case-001 and case-002
from the pinned iteration-4 snapshot. These are development cases with disclosed
developer exposure, not a blind holdout. Installed Gemma3 4B only; no native Harbor
parity claim. No external ground-truth content is loaded until both predictions
are frozen. Existing native baseline/oracle artifacts remain unchanged.

Initial input: visible file catalog plus first 2048 characters of alert.json.
Model can read (512/1024/2048 characters) or literal-search any allowlisted file.
At most six inference calls per case, at most five model-selected evidence reads,
final call allows only diagnosis. Session evidence IDs are issued by the host and
stored with verbatim text and file hashes. No shell/filesystem capability.

Diagnosis contains code/no_code/unknown decision, full commit hash or null,
first-failing service, blast radius, remediation, explanation, citations and next
verification. Code requires a full 40-character hash; no_code and unknown require
null. Only explicit no_code maps to native literal none; unknown stays null.
Citation existence and commit occurrence in delivered text are separate checks,
not proof of causal entailment. Preserve native binary/graded scoring separately.

Settings: temperature 0, seed 29, num_ctx 16384, num_predict 900, top_p 1, top_k 40;
decoder-only schema. Canonical serialized JSON bodies are copied and hashed before
send. Per-call timeout 60 seconds, total 12 calls, 12-minute start-call deadline.
At most 12000 serialized message bytes per prompt; record actual prompt tokens
and reject reported counts leaving insufficient output capacity. This is a bounded
adapted retrieval condition, not an equal-context baseline comparison.

No retries; halt batch on transport failure. Preserve error, budget-exhausted and
not-run cases in the denominator. No diagnosis fallback or truth-based repair.
Validate loop offline (request/answer, invalid cause-kind, citations, budgets and
frozen snapshots), then freeze source/spec/input hashes before live calls. Report
acquisition, native commit/service scores and manual evidence-support observations
separately. Proposed remedies are not executed or claimed safe.
