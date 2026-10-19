# Supplied-architecture, change-aware incident replay: development protocol v1

Written before model execution, 2026-09-22. This is an engineering development
check, NOT a new confirmatory benchmark or publication result. Do not pool these
authored cases with RCAEval or external incident counts.

## Scope and design

Use an explicit versioned service map plus architecture.md and deployed source.
No topology is reconstructed from traces. Two actual local HTTP endpoints execute
checkout -> pricing in one Python process on loopback. This is a small lab, not
separate containers or a real service mesh. Capture actual request results, logs,
linked spans, cohort-level request/error counts and measured durations. Metrics
are derived from those spans and are not independent signals or resource metrics.
Use synthetic eu/us and mobile/web cohorts, no personal data or secrets.

Four development scenarios, one request per cohort before and after the change:
1. A committed pricing contract regression changes amount to total only for
   eu/mobile. Pricing returns 200; checkout fails when reading amount.
2. Pricing is unavailable without a new deployment. All requests fail.
3. A behavior-preserving checkout deployment coincides with pricing unavailability.
4. A behavior-preserving checkout deployment, all requests healthy.

Record evaluator truth separately. It must not be passed into packet construction
or prompts. Perform a predesigned local rollback for case 1 and record recovery;
this is NOT a model-selected fix or mitigation success score.

## Comparison and budgets

Every scenario has the identical metrics/logs/traces and service inventory in two
conditions: telemetry_inventory and full_context. The latter additionally gets
the supplied architecture, actual deployment snapshot diff and deployed source.
This is a bundled context comparison, NOT an isolated code, graph or architecture
effect. No equal-token padding; report prompt tokens. No human time baseline.

One installed local model: gemma3:4b, record digest before/after. Eight total calls,
no automatic retries, temperature 0, seed 29, num_ctx 16384, num_predict 1200,
top_p 1, top_k 40, 180-second timeout. Fixed telemetry-first order, with cold/warm
effects acknowledged; no causal latency comparison. Schema-constrained output.
All prompts and source snapshots/hash manifests are saved before inference.
No model-size claim: later comparisons must run the complete workflow with matched
retrieval/tool budgets and distinguish context capacity from parameter count.

## Gates and interpretation

- Collection: all baseline requests succeed; regression affects only eu/mobile;
  outage scenarios fail; healthy control succeeds; rollback recovers all cohorts.
- Provenance: exact deployed hashes, no latest-HEAD substitution; source/map from
  committed files; identical telemetry across treatments; no evaluator labels.
- Output: schema, service inventory and citation/commit existence checks. A valid
  reference does not establish supporting evidence or mechanistic correctness.
- Report all eight terminal rows, schema errors, root match, full-context commit
  match, false commit blame on controls, and raw output. Commit recovery is not a
  fair telemetry-only score because that condition has no commit inventory.
- Human review required for mechanism, counterevidence, mitigation safety and
  verification. No operational fix or model recommendation executes automatically.

Failures inform the next version on development data only. Larger independently
held-out incidents, repeated runs, an existing framework baseline, calibrated
uncertainty, human comparisons and code/deployment provenance are still required
for broad claims about diagnosis quality or reduced engineer time.

## Known limitations

No live mesh/registry/Splunk connector; no enterprise scale; no automatic secret
redaction or prompt-injection robustness claim. Fixture evidence is safe for the
local-only model by construction. The loader marks generic source as requiring
review/redaction before export. Startup/source collection latency and model latency
are recorded separately; a small fixture cannot establish production latency.
