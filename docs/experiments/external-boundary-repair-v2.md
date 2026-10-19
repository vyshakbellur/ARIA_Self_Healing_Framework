# External boundary and exact-span repair: completed

Date: 2026-09-16. This implements the fixes authorized after the completed
[139-case diagnosis](../../experiments/external/rcabench-fse/error-diagnosis-v1/README.md).
No raw data, prior audit records, or frozen RCAEval model results were rewritten.

## Outcome

All **1,422/1,422 cases pass** the v2 semantic contracts. The 139 previous errors
are resolved; no case was excluded. Every one of the 1,283 previously passing
cases retains its exact summary hash. All 1,422 cases retain identical required
input-member hashes between v1 and v2.

| Audit accounting | Verified count |
|---|---:|
| Normal-trace rows exactly at END, excluded from evidence | 145 |
| Normal-metric rows exactly at END, excluded from evidence | 5 |
| Abnormal-metric rows exactly at END, excluded from evidence | 5 |
| Full-field-identical extra span rows collapsed for topology | 2,277 |
| Cases containing those span repeats | 7 |
| Residual semantic-contract failures | 0 |
| Label/candidate mismatches | 0 |
| Cases with zero comparable gauge series | 0 |
| Cases with zero trace edges | 0 |
| Cases with some metric candidates unobserved in traces | 1,422 |

The last row remains an important observability limitation. Contract pass is
not proof of complete topology, evaluation eligibility, or diagnosis accuracy.
The evaluation population/split and external inference remain unfrozen/unrun.

## Implementation

- `partition_end_boundary` reconciles inclusive export with the declared
  half-open window. START is accepted, exact END is audit-only, and before-START,
  after-END, invalid or timezone-naive timestamps still fail. An empty usable
  window fails. Partition entries retain original row references.
- `exact_trace_duplicates` compares every exported field, including nested
  metadata and value types. Only exact repeats are collapsed. Different
  service, parent, timestamp or non-topology metadata for one trace/span key
  fails. Per-key original multiplicities are recorded.
- The population reader loads all normal-trace columns before deduplication;
  comparing only graph-projected columns would miss metadata conflicts.
- Metric resource mapping and graph construction receive only inside-window
  evidence. Metric and trace accounting explicitly conserve original rows.
- The v2 summarizer verifies completion, exact original case membership,
  source snapshots, member hashes, status counts and row conservation before
  generating a new exclusive summary directory.

Changed implementation files are
[`rcabench_semantic_contracts.py`](../../scripts/rcabench_semantic_contracts.py),
[`audit_rcabench_population.py`](../../scripts/audit_rcabench_population.py), and
[`summarize_rcabench_population.py`](../../scripts/summarize_rcabench_population.py).
The old strict trace-graph and timestamp helpers remain available; the new
partition/dedup steps are explicit at the population-adapter boundary.

## Tests and real-data verification

Final full suite: **187 passed, 1 skipped**, 20.25 seconds. The skip remains
visible rather than being reported as a pass. Added tests cover boundary
membership, row conservation, empty usable windows, graph/root multiplicity,
metadata-only duplicate conflicts, prevention of boundary-only candidates,
label nonserialization and summary-count tampering. Two additional tests cover
the separately reported context-intervention diagnostic.

```sh
.venv/bin/python -m pytest -q -p no:cacheprovider --basetemp=/Users/vyshakathreya/Documents/ARIA_Self_Healing_Framework/experiments/test-tmp-boundary-final-20260916
```

The real development smoke case passed with unchanged member and summary
hashes: 178,626 unique normal spans, 7,218 roots, no boundary or duplicate
repairs on that case. Its artifact is `population-semantic-smoke-v2`.

The subsequent full population audit ran from 04:38:41 to 07:29:28 UTC on
2026-09-16. Its exclusive output is
[`population-semantic-v2`](../../experiments/external/rcabench-fse/population-semantic-v2/status.json),
and the verified summary is
[`population-semantic-summary-v2/summary.json`](../../experiments/external/rcabench-fse/population-semantic-summary-v2/summary.json).
These commands are recorded for reproducibility; do not rerun them into
existing output directories:

```sh
.venv/bin/python -m scripts.audit_rcabench_population
.venv/bin/python -m scripts.summarize_rcabench_population
```

Summary payload SHA-256:
`b8b4f0ab4f357a6f6aca7bf976a8a2e415bf6ed4448637a1cae66be4031022ca`.
Status file SHA-256:
`042ec9d420e2213fe797459eee71f58e9ba8c671124c30b2a00eded80541e784`.
Source snapshots and case-record hashes are preserved with the summary. The
durable process log is `population-semantic-v2-process.log` beside the run.

## Sprint decision

The boundary/exact-repeat repair sprint is closed. Do not repeat the scans or
turn quality-audit passes into model scores. The next sprint is the
same-summary deterministic baseline and BARO order/tie diagnostic, followed by
a frozen external protocol with a compatible published LLM baseline. See the
[scientific critique](../../aria_paper/CRITIQUE_2026-09-16.md).
