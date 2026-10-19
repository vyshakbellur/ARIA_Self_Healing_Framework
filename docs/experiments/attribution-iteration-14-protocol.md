# Iteration 14/25 — compact cross-service evidence API

Zero model calls. Reuse ExternalEvidence's verified in-memory snapshot and existing
read/search interface; add bounded deployment_index and exact-hash inspect_change
operations in a separate subclass. No evaluator, README or arbitrary path access.
Index pages contain service/timestamp/full hash for every deployment in native
order, without causal ranking or filtering to the alert service. Change reads are
paginated canonical JSON of the complete native commit object, not summaries.
Retain source file SHA-256, record index, serialization hash, offsets and explicit
missing/truncated states. Response cap 4096 serialized bytes, six index rows/page,
change length <=2048 characters; charge existing session call/byte budgets.

Offline tests: cross-service inclusion, exact lookup/pagination, absent commits,
duplicate hashes, unknown/unsafe operations, caps and accounting. Inventory all
36 frozen visible cases without oracle reads. Measure initial catalog+alert+index
message bytes; do not claim end-to-end context sufficiency or diagnosis accuracy.

## ADR-14: paged structured lookup

Status: experimental. Date: 2026-09-26. Context: alert-local full-diff prefetch
misses upstream candidates and consumes context before investigation.
Decision: reuse verified native records through paged metadata and exact lookups.
Options: full-diff preload is simple but scales poorly; literal-only search is
cheap but service labels often do not occur in diffs; an embedding retriever adds
indexing dependencies and ranking confounds. Structured exact lookup is small and
auditable but leaves selection/ranking to the caller and costs extra tool calls.
Consequences: all-service changes become reachable; order effects and bounded
search/claim grounding remain unresolved. Do not describe this adapter as novel.
Action items: tests, all-case coverage/size audit, then a separate frozen live
integration protocol that keeps the output contract fixed and uses deadline guards.
