# Cycle 2 iteration 2 — evidence envelope boundary

Predeclared scope: add a protocol-independent, immutable evidence-envelope validator
for trusted host adapters. No model calls, new dependencies or frozen-result edits.
Do not alter the current external pilot contract before a versioned integration.

Gate: validate exact byte spans against a host-held source hash, incident and environment
identity, timezone-aware event/availability times bounded by the investigation cutoff,
and explicit source completeness. Fail closed for unknown metadata. Preserve native
content as bytes; no HTTP-centric error interpretation or causal verification claim.
Metadata must originate from trusted collectors, not model-supplied assertions.

Tests: valid REST/SOAP/GraphQL-neutral payloads; Unicode byte offsets; wrong hash,
wrong incident/environment, invalid spans, naive/future timestamps, future availability,
unsupported completeness, empty identity, duplicate IDs in a bundle and input mutation.
Targeted existing deadline, deployed-change and evidence-mechanism regressions follow.
Inspect Colima state read-only. Exit: targeted suite passes and limits documented;
runtime remains separately gated. Count this as implementation, not RCA evaluation.
