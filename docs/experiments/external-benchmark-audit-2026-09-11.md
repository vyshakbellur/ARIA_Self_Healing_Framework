# External benchmark acquisition audit

Status: source inspection complete; no external evaluation has run.

Download validation update: the raw archive completed and matched its published
MD5 on 2026-09-12 at 15:47 UTC. Exact size: 13,444,974,981 bytes. SHA-256:
`f6f593c053dcfa3f1447aaad0b978f01fc8a770a7f1fa838d0ab124be62ecfb0`.
The verification record is `experiments/external/rcabench-fse/download-status.json`.
`scripts/inventory_rcabench.py` now inventories the verified archive without
extracting files or running downloaded code. Its output is
`experiments/external/rcabench-fse/archive-inventory.json` once complete.
This acquisition milestone is not an external evaluation result.

Completed inventory: 1,422 case directories, 19,991 regular files, no missing
required metric/trace/injection filenames. The raw deposit therefore agrees
with the controller's count of 1,422; it does not explain which eight cases
differ from the paper's count of 1,430. No test-split IDs were recovered from
this inventory, so its agreement in count does not prove identical membership.

83 directories contain `.invalid` cache markers. Inspection of the verified
platform snapshot's `src/rcabench_platform/v2/datasets/rcabench.py` shows these
are written when files are missing, empty, malformed JSON, or unreadable/zero-row
Parquet, and can short-circuit future checks. All required filenames are present
in this deposit, but that does not establish readable nonempty contents.
Recompute the content contracts independently before using these cases; do not
silently exclude 83 cases based on potentially stale cache files. The inventory
records exact filenames and sizes for that audit. Preserve all cases until a
declared eligibility policy and durable per-case validation explain any exclusions.

Content audit completed: `scripts/validate_rcabench_archive.py` decodes every
Parquet data page, checks footer row counts, parses JSON, records file hashes,
and compares fresh failures with the 83 cache markers. Four targeted tests pass
for empty data, truncated Parquet, malformed JSON, and evaluator-only label
metadata. The completed audit is recorded in
`experiments/external/rcabench-fse/content-validation-v1/status.json` and
`validation.json`: 19,991 members checked across 1,422 cases, with zero detected
file-content problems. All 83 cached invalid markers lack corroborating failures
under these fresh file checks; this is not proof of semantic validity. Validation
SHA-256 is `d2d7ac4df8bb5bf6ae4d403796c8769c234fab064634884dd4eea0234a9f53c4`.
Do not repeat the completed audit. Labels, timestamps, service mapping, topology,
and split membership still need validation before any external scoring.

The [FSE reviewer artifact](https://zenodo.org/records/19513398) explicitly
contains a reduced benchmark and sampled reproduction assets. Its 96.1 MB
archive cannot be assumed to provide the full raw evaluation population. The
record advertises a newer version whose contents were not verified in this audit.

The [separate raw-data deposit](https://zenodo.org/records/17105974) supplies
`rcabench-absolute_anomaly.tar.gz` (13.4 GB), with published MD5
`96d32ae290e06be7d4e251be02b36cb8`. It also contains source and platform ZIP
snapshots. The raw-data record displays no license; check redistribution terms
before packaging any telemetry into ARIA's public artifact.

The [current controller configuration](https://github.com/OperationsPAI/rcabench-leaderboard/blob/main/config/benchmark.json)
pins `HamsterStation/rcabench-fse`, revision `v1.0.0`, manifest SHA-256
`588165081264b3de851b7b3b7ec59d27a5258107ad04c56d8c1c3f2a5ff76da7`.
It expects 1,422 total cases, 1,126 train, and 296 test. The
[paper project](https://operationspai.github.io/revisiting-rca-evaluation/)
reports 1,430 validated cases. This difference is unresolved. These sources
must not be represented as an identical frozen population without a manifest
comparison. The current repository also cautions about dataset redistribution.

Acquisition update, 2026-09-12: both small source ZIPs were downloaded and
verified against their published MD5 hashes. The 13.4 GB raw telemetry download
was started (initial tool session 66077, curl timeout 1,800 seconds). The helper
`scripts/acquire_rcabench.py` supports continuation and final checksum validation;
invoke it only after that initial downloader exits. No archive extraction or
external model evaluation has been performed.

An in-memory schema inspection of the already received first development case,
`ts5-ts-order-service-stress-svfvxk`, found separate normal and abnormal metric
Parquets with `time`, `metric`, `value`, `service_name`, and Kubernetes resource
attributes; normal traces contain trace/span/parent IDs, service names, and
durations. Reserve this inspected case for development, not evaluation. This
inspection does not validate the still-incomplete archive's checksum.

The verified upstream source adapter coalesces container/deployment/statefulset
names, pivots mean values per timestamp, and backward/forward fills missing
cells. That fill policy differs from ARIA's no-imputation contract. An external
adapter must declare this difference explicitly or use a separately specified
summary without imputation. Do not silently claim identical inputs.

The controller's
[service evaluator](https://github.com/OperationsPAI/rcabench-leaderboard/blob/main/src/rcabench_leaderboard/evaluation.py)
reads `converted/injection.json` ground truth and ranks service answers. These
labels must be evaluator-only. A static dependency graph or a pre-fault trace
graph must be verified from the downloaded data before implementing the context
intervention. Repository `main` links above are discovery sources, not frozen
implementation dependencies; resolve commit hashes at adapter implementation.

Next completion test: verify an official raw archive checksum, inspect its
manifest and telemetry schemas without executing bundled scripts, reconcile
case counts, and freeze development/evaluation IDs and topology provenance.
