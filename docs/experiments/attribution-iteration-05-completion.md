# Iteration 5/25 — external evidence access validated

## Outcome

A read-only, bounded evidence adapter now covers all 36 frozen RootCauseBench
cases and all 291 visible files, including the three optional status feeds.
Integration checks rejected 108 evaluator, README and cross-case requests.
Zero model calls: this is an evidence-access result, not diagnosis accuracy.

Protocol: [iteration 5](attribution-iteration-05-protocol.md).
Results: [generated summary](../../experiments/external/rootcausebench-evidence-boundary-v2/summary.json)
and [per-case coverage and request audit](../../experiments/external/rootcausebench-evidence-boundary-v2/coverage.json).

## Implemented contract

Trusted host code constructs `ExternalEvidence(artifact, "case-001")`. Only its
JSON `request` interface is exposed to a future model, not the Python instance,
filesystem, shell or evaluator. Supported operations:

- `{"operation":"catalog"}` returns allowlisted file names, lengths and hashes.
- `{"operation":"read","file":"logs.ndjson","offset":0,"length":4096}`
  returns unchanged text, provenance, continuation offset and truncation status.
- `{"operation":"search","file":"logs.ndjson","query":"timeout","offset":0}`
  performs case-sensitive literal search with up to ten snippets and pagination.

Offsets count Unicode characters. Sessions allow 16 operations, at most 131072
serialized response bytes, and 4096 characters per read. Requests are bounded to
8192 serialized ASCII-JSON bytes. Invalid operations consume a call; exhaustion
stops delivery. These are character/byte limits, **not tokenizer-measured limits**.
Model context length still needs separate enforcement in the inference driver.

Before serving requests, the adapter checks the frozen manifest hash and selected
file hashes, rejects symlinks and unexpected/duplicate files, requires all core
modalities, and loads verified UTF-8 text into an in-memory snapshot. Subsequent
disk changes cannot change delivered snapshot content. It never parses oracle
labels. Integration initialization hashes complete files; read checks inspect
bounded prefixes. This does not establish semantic retrieval quality on large
logs, traces or CSVs.

## Testing and review

Full suite: **338 passed, 1 skipped in 25.51 seconds**. Ledger: 5/25 complete.

Twenty new unit cases cover pagination, literal-search behavior, optional feeds,
traversal/cross-case access, missing evidence, changed manifests/data, symlinks,
duplicate/unsafe manifest entries, invalid JSON-shaped actions and budget limits.
The first integration artifact, v1, is retained. Review added request-size and
malformed-action guards; v2 repeats all-case validation with that updated source.
Both versions and the prior baseline artifact pass their recorded hash checks.
No existing experimental result was overwritten.

This boundary assumes a trusted host and a frozen trusted status/manifest. It is
not protection against a malicious local process racing file reads, and hashes
are integrity checks, not externally signed authenticity. Do not expose arbitrary
Python or shell execution to the model. Retrieved telemetry is untrusted data;
instruction text inside it must not gain control of the host. Live prompt-injection
resistance and model use of the tool are not established by these unit checks.

Testing-strategy guided contract and integration coverage; code-review added
malformed/oversized request handling; documentation keeps capability limits and
native-versus-adapted claims explicit.

## Next gate

Freeze a small live tool-action positive-control protocol using installed local
models before external diagnosis. Require requesting a missing synthetic fact,
receiving it via this bounded interface, and producing an answer grounded in the
returned evidence. Preserve first responses, failures, timeouts and call counts.
Compare the existing interface against the explicitly supported action contract
without changing frozen prior experiments. Only then choose an adapted external
LLM protocol. This remains distinct from native Harbor/terminus-2 replication.

ARIA is not submission-ready; no efficacy, novelty, remediation or model-size
claim follows from this infrastructure iteration.
