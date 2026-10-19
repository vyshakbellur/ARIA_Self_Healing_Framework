# Iteration 13/25 — dual-clock deadline safeguards

Zero model calls. Reproduce deadline violations with injected clocks, not sleeping
or restarting services. Add a gate checking both wall and monotonic elapsed time
before requests and after responses, failing closed on backward clock movement.
Apply the stricter remaining batch/call budget to socket timeout. A late response
is retained raw but rejected as a compliant diagnosis; the batch closes to new
calls. Transport errors also close it. No retries or modification of prior runs.

This cannot cancel work while the host is suspended or prove backend cancellation;
it prevents accepting late data and launching further calls once control returns.
The new policy conservatively requires completion inside the batch budget, not
merely starting before it. Record this change explicitly in future specifications.

Tests: ordinary completion, wall-only jump, monotonic-only jump, backward clocks,
batch expiry, remaining timeout, overlapping begin rejection, and late raw response
retention through a mocked runner path. Run full suite and record outcomes. No
latency/accuracy or publication claim follows from an infrastructure-only fix.
