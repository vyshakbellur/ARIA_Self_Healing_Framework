# Iteration 7/25 — clean request provenance replication

## Outcome

**The clean host-side provenance gate passes.** Fourteen calls completed in a
143.99-second call span, with 699 generated tokens, maximum observed prompt count
779, unchanged model digests, and zero first-request token contamination. All
serialized request hashes, delivered file contents and evidence hashes verified.
See the [artifact-generated table](../../experiments/runs/live-action-controls-analysis-v2/README.md).

Both models pass both decoder-only controls. With schema text also in the prompt,
4B selects the wrong tool in both controls; 12B retrieves/copies the correct token
but adds an unsupported failure location in both. All eight stage outcomes match
the earlier run. The earlier mutated audit remains invalid; this new run supplies
clean evidence instead of retroactively repairing it. Ledger: 7/25 complete.

## Design and qualification

The [protocol](attribution-iteration-07-protocol.md) repeats the eight synthetic
jobs with frozen iteration-6 fixture bytes, model digests, options, job ordering,
prompts and schema values. Original v1 artifacts remain untouched. The logger
deep-copies request bodies before any later conversation updates, and hashes the
exact serialized bytes supplied to the HTTP client.

Implementation qualification: serialization now uses canonical JSON key ordering
for reproducible hashes after saving/loading records. This changes transport key
order, including schema property ordering, even though parsed schema values and
prompt strings are unchanged. Therefore this is **not a byte-identical transport
replication**, and any outcome change cannot be attributed solely to logging.
Schema property ordering could influence constrained decoding. No outcome-driven
retry or additional prompt adjustment was made.

The analysis checks first-message count and token absence, request-body hashes,
schema/options equality, first-response linkage, and exact delivered file content,
file hashes and evidence-response hashes in every two-call interaction. This is
host-side serialization provenance, not an independent network packet capture.

## Tests and limits

Two added unit tests verify byte-preserving fixture reuse and rejection of changed
source data. Full suite: **344 passed, 1 skipped in 26.06 seconds**. The testing-
strategy skill kept fixture, request and response boundaries separately testable;
documentation makes transport-order and statistical limits explicit.

These are instructed synthetic controls. Each pair shares its first prompt and
differs only in the later retrieved random token. They are not independent RCA
cases, a model-size study or evidence of autonomous investigation. A clean
request/response gate supports moving to an external development pilot; it does
not validate causal explanations or safe remedies. ARIA is not submission-ready.

## Next bounded step

Build and offline-test an adapted external action/answer loop over the verified
read-only adapter, then run a small prospectively fixed external pilot. Use opaque
case-001 and case-002 as development cases, not an unseen holdout; retain prior
developer exposure disclosure. Use installed 4B first, at most six inference calls
per case (12 total), with all failures and exhausted budgets retained. Freeze the
exact prompt, schema, input hashes, retrieval and context budgets before calls.
Decoder-only schema presentation is provisional, not a universal recommendation.
Keep explicit known-no-code distinct from uncertainty, preserve native scoring,
and separately audit service localization, attribution evidence and remedy claims.
Do not claim native Harbor parity or execute remediation.
