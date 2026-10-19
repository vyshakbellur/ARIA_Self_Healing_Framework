# Cycle 2 iteration 3 completion

Added `aria/investigation/incident_snapshot.py`: versioned in-memory collector-record
adapter that calls the envelope validator and returns deterministic immutable JSON
bytes for model consumption. Explicit observation/evaluator-only classification,
mandatory visible metadata, source-hash verification, cutoff/scope checks, duplicate
ID rejection and an exact serialized-byte budget prevent silent truncation or fallback.
UTF-8 payload spans preserve native content rather than interpreting HTTP status.

Tests: **87 passed in 0.24s**, covering the new snapshot adapter, prior envelope
validator and existing external pilot/evidence regressions. Oracle mutation leaves
the visible packet unchanged; missing/future metadata, corrupt sources, wrong scope,
invalid UTF-8 and budget overflow reject the packet. No inference calls or VM actions.

Limits: this is integration of the envelope into a new snapshot adapter, not yet an
integration with the inference runner or a live collector. Host records must be
independently trustworthy; the adapter cannot establish that a collector's timestamps
or role classifications are true. Observation content could still contain answer
hints, requiring a separate capture/label audit. Existing snapshots are not backfilled
with invented metadata. Empty evidence is explicit, not a successful investigation.
Tests do not establish RCA accuracy, protocol parsing coverage or user time savings.

Next: move beyond schema-only tests into the paired executable upstream-data versus
downstream-validator regression slice. Capture real execution output into this v1
adapter with host-observed availability, distinct private oracle, and source/revision
identity. Test symptom similarity, different causal origin, and recovery assertions
offline before any inference. Preserve existing benchmark/inference results.
