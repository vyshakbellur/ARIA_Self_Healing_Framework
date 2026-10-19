# Summary/order diagnostics v2: instrumentation amendment

2026-09-21. The full [v1 protocol](summary-order-protocol-v1.md) remains in force
for predictions, cases, failures, comparisons and multiplicity. This amendment
changes diagnostic recording only; it does not alter BARO or the summary rule.

The v1 execution stopped after37complete cases/185saved rows because the newly
written tie auditor rejected a nonfinite score from upstream BARO on
`re1ob_cartservice_disk_5`. BARO itself returned a ranking. A nonfinite internal
score is therefore not silently converted into a new algorithm failure.

V2 keeps native upstream scores/order for reconstruction and verifies that the
reconstructed ranking equals BARO's returned ranking. Nonfinite score values
are serialized as explicit kind strings with null numeric values where needed.
When the top score is nonfinite, a finite top-score tie set is not identifiable;
an empty reported tie list must not be interpreted as a unique winner. Cases
with any nonfinite scores are counted separately. No imputation, score repair,
case exclusion or change to the algorithm's prediction is permitted.

Preserve v1, execute into an exclusive v2 directory, and require every saved v1
prediction/correctness/input hash to reproduce. Recomputing deterministic
predictions after this instrumentation interruption is disclosed; it is not
selective retry of algorithm failures. Do not summarize the partial v1 as a
completed experiment. Add a missing-value regression fixture for this condition.
