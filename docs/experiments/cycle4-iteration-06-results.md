# Iteration 6: evidence boundary and difficulty review

Question: does the admitted flag case provide a difficult, non-leaking diagnosis
test, or merely a useful integration control? No new capture or model calls.
Method: inspect all three saved OTLP signal files by phase timestamps, selected
request trace IDs and observed catalog hostname. Preserve raw captures unchanged.
Reproducible descriptive analysis: `scripts/audit_cycle4_evidence_boundary.py`.

| Phase | Selected trace spans | Selected logs | Catalog metric points |
|---|---:|---:|---:|
| Baseline | 48 | 12 | 26 |
| Fault | 45 | 9 | 58 |
| Recovery | 48 | 12 | 29 |

Files are cumulative collector snapshots, not already phase-filtered datasets.
For example, the fault snapshot contains 2,149 spans but only 95 begin in its
window; 45 also match selected request IDs. Feeding whole files would introduce
irrelevant earlier traffic. Feeding recovery outcomes into pre-repair diagnosis
would leak future evidence. Neither problem has been passed to a model here.

Nine selected fault spans contain the explicit flag-failure phrase; zero in the
other phases. Selected logs comprise proxy access logs and catalog Product Found
records: six successes in baseline/recovery, three control successes in fault.
This is consistent with the failure returning before product lookup. Log counts
alone are not an error-frequency estimate over production traffic.

The metric totals are timestamp/host-selected observations, not incident counts or
anomaly scores. In particular, cumulative histograms cannot be interpreted as
phase-only error rates without reset-aware interval differencing. Log selection
in this descriptive audit joins trace IDs, not independently checked span IDs.

Decision: retain this as a transparent positive control, not a novelty demonstration;
do not spend on another predictable paid success. Before comparator evaluation,
create explicit as-of evidence views, retaining real diagnostic messages while
excluding evaluator labels, intervention commands and future recovery. Do not
artificially erase informative telemetry merely to manufacture difficulty.
Next substantive gate: independently sourced data/configuration or dependency
failure with recent-but-undeployed changes, then the iteration-7 campaign review.

## Prior-art check, September 30, 2026

[EviRCA](https://arxiv.org/abs/2609.19825) already separates deterministic telemetry
extraction from reasoning. [DiagGuard](https://arxiv.org/abs/2608.21310) already
combines grounding and verification and evaluates diagnostic trajectories.
Thus structured retrieval, clean evidence and verification are baseline engineering,
not sufficient ARIA novelty. These sources were rechecked; their experiments were
not reproduced in this iteration. Any narrower evidence-applicability contribution
still needs an equal-access comparison that measures false attribution and coverage.
