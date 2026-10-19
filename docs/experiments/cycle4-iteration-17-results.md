# Iteration 17: configuration evidence frozen before diagnosis

Result:20-document library frozen in
`experiments/runs/cycle4-iteration17-config-view-v1/`. It contains18 requests,
6 distinct observed runtimes,160 spans,36 correlated OTLP logs,114 metric groups,
3 configuration observations,3 database snapshots and3 raw frontend log-stream
pairs across three pre-repair windows. Observation size322,740 serialized bytes;
retrieval remains paginated, not a single model context dump.

Question: can the new case expose real source/config/telemetry evidence without
leaking recovery or assuming the legacy single-catalog runtime shape? Competing
failure modes: accidental future evidence in cumulative OTLP files, omission of
the restart control, losing the request currency, or treating reference source as
attested deployed code. The new projection handles each explicitly.

`aria/investigation/config_observation.py` retains baseline, restart-control and
fault windows but exposes timestamps rather than experimental phase labels. Requests
retain currency. Spans are filtered by selected request IDs and span time; OTLP
logs additionally require a selected trace/span pair. Metric points require observed
host identity and a timestamp in the window. They remain cumulative observations,
not inferred error rates. Services lacking host identity can lack selected metrics.
Runtime records are deduplicated so stable dependencies are not made artificially
ambiguous. Config observations retain unsigned recorded revision and runtime values.

Raw frontend stdout/stderr remain available with capture-window and container
identity, but lack individual timestamps and request IDs. Do not equate their three
errors with exact request joins. Explicit observed request counts are available;
these samples do not estimate a production failure rate.

`scripts/freeze_cycle4_config_view.py` reuses PilotLibrary and TraceIdentityQuery.
Original Git config messages/diffs are retained, including synthetic baseline/candidate
wording; no causal verdict is added. Five immutable reference-source files from the
public checkout cover product routing, currency RPC and conversion implementation.
These are scoped source access, not a complete-repository coding agent. The source
revision is not claimed to match the prebuilt application image.

Six boundary checks passed: exact selected request set, no recovery request IDs,
no recovery frontend container, no phase fields in windows, original capture hashes
unchanged, and complete paginated trace-query coverage. Recovery results, admission
verdict, mutation/cleanup commands and runner source are not model documents. Frozen
source copies and catalog/content hashes support reproducibility, not scientific
novelty. Tests also exercise poison extra fields and inaccessible recovery records,
duplicates, overlapping/reordered/missing windows, out-of-window requests and size
overflow.21 focused tests passed; full suite639passed1skipped in23.64s.

No inference/API cost and VM remains stopped. Testing-strategy guided the leakage
negative tests; documentation preserves the distinction between valid observed
clues and evaluator-only future evidence. Next: bounded ordinary/checklist pair on
this identical library, same structured trace tool and prospective report contract.
Do not claim policy superiority if both solve the obvious endpoint misconfiguration.
