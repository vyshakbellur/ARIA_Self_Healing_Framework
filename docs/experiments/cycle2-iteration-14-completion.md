# Cycle 2 iteration 14 completion

Artifacts: `experiments/runs/cycle2-iteration14-price-journey-v1`. Live image IDs
matched recorded baseline/mutant/baseline builds. All18 measured API responses were
HTTP200. Target price was USD101.96 in baseline, USD10100.96 under mutation, and
USD101.96 after restoration (three requests each). Control remained USD21.95 in all
nine requests. Both database rows were unchanged across phases. Catalog fault flag
remained off with unchanged file bytes. This validates a silent wrong-result fault
and recovery through the real frontend/catalog path, not merely a synthetic function.

Important incomplete evidence gate: none of the18 requests had both required services
joined by trace ID in its same-phase snapshot. Logs/metrics/traces files were captured,
but per-request trace coverage is NOT established. Three-second collection wait may
be insufficient or another collection issue may exist; not yet diagnosed. Do not
fill earlier packets with later telemetry or infer observed topology from Compose.
Each phase took two readiness probes; their failures remain separate from the18
measured price responses. Analysis and input hashes saved separately from raw capture.

18 existing gate/provenance/container tests passed. New live runner/analysis executed,
but need dedicated failure-path tests. Baseline image restored in finally and VM
stopped. No inference, production actions, DB/flag edits or deletion. Prior vet issue
remains. Single authored scenario, not18 independent incidents or model diagnoses.

Next: diagnose trace delivery/flush/correlation offline against preserved snapshots;
add bounded collection-watermark validation and runner cleanup/error tests. Recapture
only under a new protocol if needed, preserving this incomplete trace result. Build
model-visible evidence only after source availability/cutoff and label isolation are
established. No developer/customer time-savings claim yet.
