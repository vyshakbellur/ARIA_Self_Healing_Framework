# Iteration 8: symptom-matched data corruption admitted

September 30, 2026. Protocol: `cycle4-iteration-08-protocol.md`.

## Outcome

The unchanged baseline catalog image returned the same wrong target price as the
earlier application-code fault, this time because the stored price was changed.
The control product stayed correct. Restoring the stored value restored the target
response. Independent admission passed all18 request response/identity/trace checks.
These are repeated observations of ONE authored scenario, not18 independent faults.

| Phase | Target HTTP / price | Control HTTP / price | Catalog deployment |
|---|---|---|---|
| Baseline | 200 / USD101.96 | 200 / USD21.95 | Baseline image |
| Data fault | 200 / USD10100.96 | 200 / USD21.95 | Same image and instance |
| Recovery | 200 / USD101.96 | 200 / USD21.95 | Same image and instance |

Three requests per product per phase. Database snapshots differ only in the intended
target price_units; nanos and all other selected rows remain unchanged. Source-build
records include the transform commit but its image was not deployed in this run.
The runner restored original selected database rows, flags remained unchanged, and
the wrapper stopped the benchmark VM. No cleanup error was recorded.

## Tests, artifacts and limits

-20 selected capture/contract tests passed before launch.
-11 focused data safety/admission tests passed after adding the independent checker.
-Full software regression:588 passed,1 skipped in23.02s.
-Live SQL negative control rejected a zero-row guarded mutation and verified that
  the selected table data was unchanged. This is actual database execution, unlike
  unit checks that inspect SQL guard syntax. No claim of live multirow rollback testing.
-Independent checker compares expected prices, counts, distinct traces, catalog
  resource identities, image, runtime stability and database states. It does not
  establish production representativeness, signed provenance or statistical efficacy.

Artifacts: `experiments/runs/cycle4-iteration8-data-journey-v1/`; runner source,
commands, phases, raw telemetry snapshots, source-build mapping, SQL negative control,
cleanup status, independent-admission.json and admission-source.py are preserved.
Scripts: `scripts/cycle4_data_capture.py`, `scripts/audit_cycle4_data_capture.py`.
Both refuse to overwrite their result artifacts. No API or local inference calls.

## Scientific interpretation and next decision

Alternative code and data causes can produce the same HTTP200 price symptom. A
status-only detector or recent-commit heuristic cannot distinguish them by that
symptom alone; deployment and database observations provide discriminating evidence.
This does NOT show that an LLM fails, or that ARIA outperforms one. Researcher-executed
restoration is not agent-executed remediation. Earlier and current captures are not
a contemporaneous randomized experiment and share the same stack and target product.

Continue to the iteration9 as-of evidence protocol before spending on comparison.
During preparation, PilotLibrary's `deployments` document was found to contain build
mappings, not proof that each image was deployed. Use separate build-provenance and
runtime documents in a new version; never relabel frozen earlier results. Preserve
actual diagnostic signals but exclude future recovery and evaluator intervention
records. Both ordinary/checklist agents must receive the same evidence/tools.

Testing-strategy guided separate software, database guard and business-admission
checks; documentation preserves the distinction from model accuracy and novelty.
