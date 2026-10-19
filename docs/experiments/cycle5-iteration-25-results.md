# Cycle5 iteration25 — BARO variant discrepancy resolved

Question: are307/400 and309/400 inconsistent scores of the same baseline, or
different column-order variants? Acceptance criterion: match each archived case
on input hash/order, status, prediction, metric/service rankings, correctness and
telemetry hash; aggregate equality alone is insufficient. Offline only, no API or VM.

Executed `scripts/cycle5_reconcile_baro25.py`. Its exclusive new output is
`experiments/runs/cycle5-iteration25-baro-reconciliation-v1/summary.json`.
All800 archived rows match on all eight fields with unique keys and identical
400-case populations:

| Archived variant | Later variant | Correct/400 |
|---|---|---:|
| baro_all_candidate_metrics | all_original |219|
| baro_prompt20_metric_series | selected_ranked |307|
| No archived counterpart | selected_original |309|

The original runner selects metrics in robust-effect order and retains that order
in its dataframe. The later factorial study separately restores original column
order for the same selected identities. Twelve predictions change; net correctness
changes by two. The historical runner explicitly reproduced all_original and
selected_ranked, not selected_original. This independently confirms its saved
reproduction claim. The source JSONL hashes are recorded in the new artifact.

Failure layer: reporting specificity, not scoring or model inference. The frozen
manuscript's307/400 is valid for its chosen variant; it must not be silently
replaced by309/400. Later factorial results and the first-summary baseline remain
necessary context for a new manuscript version. Updated current claim register
and readiness pointer using the documentation skill; frozen papers/runs unchanged.

No new efficacy or novelty result, no paid requests, no runtime changes. Script
assertions and whitespace check passed. This is artifact verification, not a
full test-suite run or independent rerun of the BARO algorithm.

Next: a bounded final validation of the accumulated investigation implementation
and research handoff. Do not buy extra model runs absent a distinct justified
intervention. Record remaining benchmark and evaluation gates explicitly rather
than padding the cycle. Original budget and17 cycle API requests unchanged.
