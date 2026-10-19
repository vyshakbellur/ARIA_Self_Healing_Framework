# Iteration 15/25 — live cross-service index acquisition

Four fixed development cases 003–006; Gemma3 4B and v3 diagnosis semantics/options
unchanged. Replace alert-local full-diff prefetch with the first compact all-service
deployment index page in native order and expose deployment_index/inspect_change
actions in addition to read/search. Tool descriptions/action schema and presentation
change as one acquisition package; not a prompt-identical or single-component
comparison. No truth-based ranking; no replacement of failed cases.

Six calls/case, 24 total, 12000 serialized message bytes, 900 output tokens/call,
60-second call and 720-second batch budgets using both wall and monotonic guards.
Retain late raw responses, reject them and halt later calls; no retries. Initial
catalog, 2048-character alert and first six index records are automatic; up to five
model requests follow. Final step allows diagnosis only. A partial index is marked
truncated with continuation offset; model is not promised complete coverage.

Test index-to-exact-change-to-answer orchestration and v3 consistency/citation
constraints offline. Freeze sources/spec before calls and all predictions before
truth scoring. Compare descriptively to preserved iteration12, whose timing is
noncompliant, so no speed claim. Distinguish accessible commits from read diffs,
metadata citations from support, no-code false blame and context exhaustion.
