# Cycle 2 iteration 2 — completion

Implemented `aria/investigation/evidence_envelope.py`: immutable host-side evidence
records and all-or-nothing bundle validation. Checks exact SHA-256 source identity,
half-open byte spans, incident/environment isolation, timezone-aware event and
availability cutoffs, explicit completeness and duplicate evidence IDs. Native payload
bytes are preserved without HTTP-specific interpretation. No network/filesystem access
is performed by this module. Missing deployment/cohort knowledge remains explicit.

Validation: **55 passed in 3.07s**, comprising 27 new envelope tests and 28 existing
deadline, evidence-mechanism and deployed-change tests. Module compilation passed;
tracked diff whitespace check passed. New tests exercise six payload-kind labels,
not six implemented protocol parsers. No full suite run or model inference this cycle.

Read-only runtime finding: `colima list` confirms the existing `aria-benchmark`
profile is **Stopped**, configured aarch64, 3 CPUs, 5GiB RAM, 40GiB disk. Thus the
prior missing Docker context does not establish loss of the benchmark VM. No VM start,
context rewrite, image pull or prior-artifact modification occurred.

Limits: this is a library boundary, not integrated pilot enforcement yet. Metadata
must come from trusted adapters: hashes alone do not authenticate a source or prove
causality. Redaction, oracle exclusion, source authorization, deployment provenance,
semantic interpretation and remedy safety require separate integration/tests. Strict
clock ordering rejects skew; adapters must reconcile it rather than silently backdate.
No diagnosis improvement, human time saving or runtime recovery has been demonstrated.

Next iteration: connect one versioned incident-snapshot adapter to this boundary,
using independently established source/availability metadata, and test oracle exclusion
and missing metadata fail-closed behavior. Preserve the old pilot and frozen results.
Then construct the paired executable causal-mechanism slice. Runtime smoke remains
mandatory before inference; stopped VM state can be reconciled separately.
