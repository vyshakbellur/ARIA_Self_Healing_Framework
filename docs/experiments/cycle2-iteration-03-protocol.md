# Cycle 2 iteration 3 protocol

Integrate the envelope validator into a versioned in-memory host snapshot adapter.
Trusted collector records supply scope, source digest, event/availability times and
exposure classification. Fail closed for missing fields; never infer historical
availability from file modification time. Model output is deterministic UTF-8 JSON
containing only validated observation records, with a total serialized-byte ceiling.
Evaluator records are excluded before reading their payloads. No arbitrary URI fetch.

Tests: oracle payload/label changes leave packet unchanged, unknown roles rejected,
future and missing metadata rejected, modified source digest rejected, duplicate IDs,
cross-incident scope, exact byte ceiling, invalid UTF-8, stable input order and mutation.
Run prior envelope and focused pilot regressions. No inference or runtime changes.
This proves adapter isolation under trusted host classification, not semantic absence
of answer hints inside authorized telemetry. Next gate is an executable causal slice.
