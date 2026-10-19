# Iteration 9: frozen pre-repair data-fault evidence

The new versioned view separates build provenance from runtime observations and
excludes recovery requests and intervention records. No model calls occurred.

Question: could a misleading build label or future evidence confound the next
diagnosis comparison? The old `deployments` document was only a build mapping.
The new view names it `build_provenance` and explicitly distinguishes building,
running and causing a fault. All mappings remain available, including ambiguous
image mappings; the view does not adjudicate the cause for the model.

Artifact: `experiments/runs/cycle4-iteration9-data-view-v1/` contains observation,
library, catalog, source snapshots, capture hashes and boundary checks. Created by
`scripts/freeze_cycle4_data_view.py`; exclusive output creation prevents overwrite.

Results:25 documents,12 selected pre-repair requests,96 spans,24 trace/span-linked
logs,63 metric records; observation JSON180946bytes. The63 records are metric
groups, not63 independent measurements or incidents. Trace identity query preserves
catalog matches and leaves unobserved frontend/proxy runtime associations unknown.
All pre-repair request IDs present; all recovery request IDs absent; original
capture file hashes unchanged. No deployment-label document in the new library.

Tests:22 initial focused tests passed; after adding source mismatch and ambiguous
build cases, full suite596 passed,1 skipped in23.14s. Tests cover evaluator-field
exclusion, missing status preservation, duplicate requests, overlapping windows,
timezone requirements, bounded output, hash mismatch and ambiguity preservation.
An actual reconstruction of the earlier iteration3 library exactly equals its
frozen library: the refactor did not alter that comparison's evidence.

Limits: this is a timestamp-filtered retrospective view, not proof of real-time
availability. Per-item exporter arrival times and exact SQL snapshot instants were
not recorded. Those limitations are exposed to the model. Cumulative metrics are
not interpreted as window-local rates. The capture did not record incident-time
effective flag evaluations, so none are invented. Source access remains limited
to catalog build inputs; no full-repository investigation claim follows.

Decision: evidence is suitable for a bounded development comparison, not a held-out
or publication efficacy result. Next reuse the existing ordinary/checklist runner
against exactly these frozen bytes, preserving model/settings/tools/budgets and
prior outputs. Score correct data attribution, rejection of unsupported commit
blame, supporting citations and useful actionable coverage. A correct ordinary
agent is evidence against unnecessary new orchestration, not a failed experiment.

Testing-strategy guided boundary and regression checks. Documentation preserves
the uncertainty around timing, applicability and diagnostic efficacy. No API spend;
no VM started in this iteration.
