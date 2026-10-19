# Container catalog fault smoke v1

Development instrumentation check, not an RCA score or publication benchmark.
Use the pinned local OTel Demo, no external infrastructure. Record five target
product OLJCESPC7Z requests and five control product 0PUK6V6EV0 requests in each
phase. Set the existing productCatalogFailure flag on only for the fault phase,
then restore its original off value in a finally block. Preserve trace IDs,
timestamps, all responses and flag-file hashes. Never send evaluator phase labels
to a diagnosis model. Upstream fault flag names/logs can reveal the injection and
need a prospective outcome-blind evidence policy before future model evaluation.

Expected: baseline/recovery both products HTTP 200; fault target fails, control
continues HTTP 200. Keep transition requests even if flag propagation delays them.
Do not cherry-pick steady-state requests as if all requests failed. Capture OTLP
after recovery and verify request trace IDs appear, without rebuilding topology.
This proves controllable request-level failure and restoration, not source-change
causality, mitigation quality, or general diagnosis performance.
