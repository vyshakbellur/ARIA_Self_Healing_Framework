# Iteration 13/25 — deadline failure reproduced and guarded

## Outcome

Dual wall/monotonic budget checks now protect the external runner before request
reservation, immediately before transport, and after response receipt. Late raw
responses are retained with timing/error fields but cannot become accepted
diagnoses; the gate closes and later jobs are recorded as not run. Transport
errors and backward/invalid clocks also close the gate. Zero model calls.

Full suite after all changes: **394 passed, 1 skipped in 58.44 seconds**. Sixteen
new deterministic tests cover normal completion, independent clock jumps, backwards
movement, batch expiry, timeout reduction, overlapping starts, malformed budgets,
late raw retention, transport errors and suspension while persisting a request.
The exact iteration-12 output artifact hashes remain unchanged. Ledger: 13/25.

See [prospective protocol](attribution-iteration-13-protocol.md),
[guard implementation](../../aria/investigation/deadline.py), and
[regression cases](../../tests/test_deadline.py).

## Semantics and scope

The stricter remaining call/batch duration becomes the socket timeout. Both clocks
must remain within their bounds; a frozen monotonic clock cannot hide a large wall
jump. A recheck immediately before sending covers suspension between request
logging and transport. Future run specs explicitly record the new policy and
snapshot its source. Completion must now also occur within the batch window,
which is more conservative than a start-only deadline.

This is detection after execution resumes, not an OS wake lock, process sandbox,
backend cancellation mechanism or guarantee that the machine never sleeps. Wall
clock corrections can conservatively stop a valid run; backwards clocks fail
closed. No live sleep/wake integration or new provider inference was performed.
The mocked transport test exercises raw response retention and gate closure, not
an entire end-to-end external evaluation. Prior timing deviations remain disclosed.

An intermediate test run reported 392 passes/1 skip in 874.50 seconds before two
additional edge tests were added; it is not the final suite count or a benchmark.
This reinforces why local wall timings should not be interpreted as pure model
latency. The final completed run above is recorded separately.

Testing-strategy guided injected-clock tests; documentation distinguishes software
guard behavior from real-system timing guarantees. This infrastructure change does
not improve demonstrated diagnosis accuracy or publication readiness by itself.

## Next bounded step

Design and offline-test a separately versioned, context-budgeted cross-service
acquisition policy. Reuse the existing visible deployment/commit records and
provenance adapter, but avoid preloading all full diffs for only the alert service.
Expose a compact all-service deployment index and bounded exact-hash change lookup;
retain explicit missing/overflow metadata and negative evidence. Verify that the
initial packet leaves room for useful telemetry and a final diagnosis. Audit
existing available helpers before adding new retrieval code. Freeze the protocol
before model calls; keep output policy/settings fixed when evaluating acquisition.
All previous negative results, including the no-code false blame, remain intact.
