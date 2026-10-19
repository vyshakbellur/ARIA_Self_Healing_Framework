# Matched-summary and BARO order experiments: completion

Both diagnostics are complete on all 400 frozen incidents. No new LLM calls were
made; existing model predictions were compared against newly executed baselines.
No external diagnosis experiment has run. Earlier primary/model/baseline artifacts
were not overwritten.

## Evidence

Generated tables and full paired statistics:
[summary-order-diagnostics-v2/README.md](../../experiments/runs/summary-order-diagnostics-v2/README.md).
The [analysis JSON](../../experiments/runs/summary-order-diagnostics-v2/analysis.json)
has payload SHA-256
`9705a4b61493d995861757a0d9d3dbe52a0d866c4f54baf72540a6654d16127e`.
Source snapshots, input hashes, specifications, protocols and 2,000 terminal rows
are stored with that run. Every original 800 BARO prediction/input hash and all 185
saved rows from the interrupted v1 attempt reproduced.

| Method | Correct services | AC@1 |
|---|---:|---:|
| First metric in the exact saved summary | 288/400 | 72.00% |
| BARO all metrics, original order | 219/400 | 54.75% |
| BARO all metrics, robust-effect order | 225/400 | 56.25% |
| BARO selected20, original order | 309/400 | 77.25% |
| BARO selected20, robust-effect order | 307/400 | 76.75% |

There were zero terminal prediction failures among these 2,000 rows. A nonfinite
internal BARO score is separately recorded; it is not relabeled as a terminal
failure when the pinned upstream method returns a prediction.

## Interpretation

### Simple summary information accounts for substantial, not all, performance

The deterministic rule uses only the first-ranked metric's service from the
exact rendered summary. It does not see raw series, hidden numeric precision,
fault labels or a graph. It correctly localizes72%of incidents. This establishes
a nontrivial information baseline; it does not establish that the LLM follows
that rule or that the remaining incidents need topology.

Gemma4B faithful exceeds it by4.25pp and Qwen8B faithful by2.25pp; their cluster
intervals include zero. Gemma12B conditions are12.25–14.75pp higher, with positive
pointwise percentile-bootstrap intervals, but none passes the declared12-test
Holm-adjusted cluster-sign-flip family (minimum adjusted p approximately0.3984).
Pointwise intervals are not multiplicity-adjusted and are not the inversion of
the sign-flip test, so those statements are not contradictory. Do not claim
equivalence or absence of a model advantage.

### Metric selection matters under this implementation

Selected-minus-all BARO improves22.50pp in original order (95%cluster CI
[13.06,34.67]) and20.50pp in ranked order ([11.39,32.34]); both adjusted cluster
p-values are0.0039within the declared four-test family. The original22pp
difference therefore cannot be explained solely by column order.

This is the effect of the selected metric set under pinned upstream
preprocessing, missing-value handling and ranking. It does not isolate better
diagnostic information from the removal of problematic series.

### Order affects predictions despite small net accuracy effects

Reordering changes61/400predictions with all metrics and12/400with selected20.
Net accuracy effects are+1.50pp and-0.50pp respectively, neither significant in
the planned four-test family. The direct selection-by-order interaction is
-2.00pp, CI[-8.13,2.79], unadjusted exploratory p=0.5508.

All61and all12changed predictions occur in cases with nonfinite internal BARO
scores. Any nonfinite score occurs in148/400all-metric cases and15/400selected
cases, under both orders. No cross-service finite top-score ties were recorded
in the operational runs, although the synthetic tied-score regression test
demonstrates that the upstream stable ordering is tie-sensitive in principle.

Important field interpretation: `tie_audit.top_score` is the score of the first
metric returned by upstream, not a guaranteed global numeric maximum when any
score is NaN. Python's comparisons involving NaN do not define a total numeric
ordering. `top_ties_identifiable=false` denotes a nonfinite first-ranked score;
an empty tie list in that case is not evidence of a unique maximum. All four
variants keep the upstream behavior unchanged. A repaired NaN-handling variant
would be a separately declared algorithm experiment, not a silent correction.

## Interruption and testing

V1 stopped after37completed incidents when the newly written diagnostic auditor
rejected a nonfinite score. On `re1ob_cartservice_disk_5`, the post-window
`frontend_error` series has155missing values among361rows and begins with NaN;
upstream `max()` yields NaN but BARO still returns a rank list. This was an
instrumentation assumption, not a new inference failure.

The [v2 amendment](summary-order-protocol-v2.md) was saved before the new run.
It retains native ranking and audits nonfinite scores explicitly. V1 remains
preserved, and all185saved predictions, correctness flags and input hashes
were required to reproduce. No outcome-driven rule or case selection changed.

Final test suite: **203 passed, 1 skipped**. Sixteen new tests cover summary parsing,
ties, service names, hash tampering, label-only metadata changes, factorial
set/value preservation, actual upstream tie sensitivity and nonfinite-score
recording. Independent source review identified and closed the scoring-metadata
hash gate before execution.

The separate [independent validation](../../experiments/runs/summary-order-diagnostics-v2/independent-validation.md)
verified the final rows, correctness, hashes, reproductions, effect estimates,
intervals and multiplicity adjustments. Its additional clean-score subgroup
check is explicitly post-hoc and descriptive, not a new planned discovery.

## Next experiment boundary

The reserved external development case has hash-verified log/trace/metric schemas
in `experiments/external/rcabench-fse/evidence-schema-development-v1/schema.json`.
Logs include time, service, trace/span IDs, level and message; traces include
duration/status fields. That preflight is not a multimodal adapter or a verified
propagation annotation set.

The next executable work is a time-resolved evidence adapter plus development
graph-positive-controls. The [external design](external-multimodal-design-v1.md)
records the tests and unresolved freeze gates. It deliberately keeps inventory
and telemetry present under all main graph conditions. No population freeze,
propagation-specific claim or external model run is justified merely by the
completed baseline diagnostics.
