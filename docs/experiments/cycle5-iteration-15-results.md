# Cycle5 iteration15 — native report reproduction succeeds

Question: can the released Agent RCA Bench analysis be regenerated with its unchanged native code and frozen inputs? Alternatives: reproducible release; inconsistent artifacts/protocol/renderer; local environment failure. Acceptance fixed before execution: three checksum manifests pass and eight official artifact comparisons match byte-for-byte. No model rerun or telemetry replay authorized by this reproduction.

Read upstream AGENTS.md, repository run-rca-bench skill and README fully. The skill required an isolated pinned source, locked dependencies, original publication metadata and eight comparisons; it prevented conflating regenerated analysis with new agent performance. Pin `fdfbca65c87c36c6b06bddfa6d611544f13bfa34`, Apache-2.0 original repository code/artifacts; no relicensing of upstream telemetry implied.

Downloader initially refused a symlink before extracting anything. Inspected the pinned tree: the sole nonregular entry was CLAUDE.md→AGENTS.md. Retried with an explicit verified omission of that documentation alias, retaining actual AGENTS.md; no executable source changes. Snapshot manifest records this omission. Download9,569,112bytes, expansion95,136,965bytes,150 regular files, within150MB source/artifact cap. Archive hash `ed264a883d59518cb0b7fcb1242f59f9a7a7f8ce4e463c1d7a2f4c650e14dcf2`. No source telemetry or historical repository clone downloaded.

Used existing `/Users/vyshakathreya/.local/bin/uv`; installed CPython3.11.15 and57 locked packages in a separate upstream `.venv` using `uv sync --extra dev --frozen --python3.11`. ARIA remains Python3.12.7. Snapshot including environment occupies approximately340MiB; generated reproduction artifacts approximately41MiB, plus uv-managed runtime/cache. Disk check showed76GiB available before setup. The150MB limit applied to source/data, not installed dependencies. No VM/GPU or provider credentials needed.

Native composition and report commands ran offline through uv, with credential-like environment variables removed. All three published SHA256SUMS manifests passed. All eight `cmp` calls returned0:

1. Four-model composed transfer JSON.
2. Two-model-extension composed transfer JSON.
3–4. Four-model JSON and HTML reports.
5–6. Two-model-extension JSON and HTML reports.
7–8. Six-model merged JSON and HTML reports.

Complete commands/stdout/stderr and output hashes: `experiments/runs/cycle5-iteration15-native-report-v1/commands.json` and `result.json`. Native output folder: `generated.LguapU/`. Reproduction wrapper: `scripts/cycle5_reproduce_agent_rca.py`; upstream native source was not edited.

This verifies deterministic reconstruction of the released sanitized-artifact analysis. It does not verify original telemetry ingestion, rerun504 agent cells, independently adjudicate the underlying diagnoses, or establish ARIA performance. Do not copy their sample counts into ARIA results.

Additional native reporting/composition tests:89 passed in138.79seconds (`test_formal_report.py`, `test_formal_report_merge.py`, `test_split_rerun.py`). These are upstream software tests, not diagnosis cases. No ARIA test-suite rerun this iteration. No API spending; original ledger remains2,436,978microUSD available with130,000unresolved reserve and13 hosted requests in this cycle.

Scoped source inspection after reproduction: upstream `contracts.py` Diagnosis declares component/edge/node locus, mechanism, operation, onset, evidence and alternatives. `transfer_scorer.py` checks scope/locus/category/mechanism. Those inspected endpoints do not evaluate an application Git culprit; protocol/GreptimeDB revision bindings are experiment provenance, not incident deployment attribution. This is a task-boundary observation, not proof of novelty: PRAXIS and RootCauseBench still cover code/change attribution.

Decision: reuse the reproducibility and scoring distinctions, not the upstream results as our experiment. Next choose an externally sourced competing-change/data-persistence scenario with real application history, executable failure and recovery plus runtime evidence. Audit the candidate against PRAXIS/RootCauseBench/R2Act before declaring a gap. If none is admissible, say so and retain feasibility scope. Do not invent a new verifier merely because this benchmark lacks a Git output field. Candidate selection/admission is provider-free; no paid expansion until the case and endpoint are fixed.
