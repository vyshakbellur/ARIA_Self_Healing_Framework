# Cycle5 iteration16 — external lock-contention candidate, conditional admission

Question: is there a small, externally authored executable incident mechanism beyond our price-corruption cases, with inspectable application code and independent operational evidence? Alternatives: another telemetry-only snapshot, a full-stack runtime beyond host resources, a source-bearing adaptable mechanism, or a genuinely naturally occurring historical incident. Selection used source/runtime feasibility, not observed model performance.

Found [Coroot rca-lab](https://github.com/coroot/rca-lab), pinned `585c45a7bffdcfe5398776c171aad6ddac869931`. Its sc-06 scenario holds a PostgreSQL ACCESS EXCLUSIVE table lock in a transaction while sleeping. Application queries block; intended diagnostic signals include blocker identities rather than resource saturation. Source includes scenario workload/reversion and instrumented application services. These are externally authored reproductions of incident mechanisms, not evidence of a naturally occurring production outage. The full lab documents approximately8CPU/16GiB across cluster nodes; our host has16GiB total, so full deployment would leave inadequate headroom. No full cluster deployment attempted.

Fetched only25 reviewed files,122,008bytes: baseline catalog, recommendation and gateway sources, license, scenario and relevant controller/dbtool source. Git blob SHA1 and SHA256 plus byte sizes verified against the pinned tree; no truncated tree. Snapshot `experiments/external/coroot-cycle5-candidate-v1`, manifest includes four scenario-history commits. Source license is Apache-2.0. Variant implementations not downloaded. No runtime/model calls, package installs or container pulls this iteration.

Source inspection prevents two easy implementation errors: catalog startup makes a blocking recommendation RPC connection, so recommendation cannot simply be omitted; upstream Go Dockerfile hardcodes linux/amd64, whereas this Mac is ARM. A reduced local deployment must include the dependency and explicitly record any architecture-specific build recipe. Do not silently edit the upstream source or call that native reproduction.

The scenario-introduction commit `48fd06f60844ca174344375212871dea807c416f` is benchmark provenance, **not** the culprit commit for an operational incident. For this mechanism, a database session/transaction can be the causal actor without an application code regression. Do not force an exact application-commit answer. Scenario YAML, descriptive README, expectedSymptoms, controller commands and source manifest are evaluator-only; application source and independently collected runtime/database evidence may be exposed after review. Developer exposure is recorded; this is not an untouched holdout.

## Chosen next test: isolated reduced adaptation

Retain the existing ARIA lab/results. Use a separately named Compose project and fresh disposable PostgreSQL store, catalog, recommendation, gateway and collector. Reuse the existing local container VM only after checking resources and other running workloads; do not change unrelated containers. No Kubernetes operators, other application services, or production-size seed data. This is an adaptation of the mechanism, not native sc-06 recovery-controller reproduction.

Testing-strategy skill separates the next gates:

- Unit/contract: owned-session cleanup predicates reject wrong identifiers; command/resource/time bounds enforced; partial failures preserve diagnostic records and attempt cleanup.
- Integration: record exact source/build/container identities, request/trace joins and database blocker/waiter identities. Preserve timestamp precision limitations. No inference from names alone.
- End-to-end: healthy requests first; acquire the real table lock; repeat the same bounded workload and collect waiting queries plus observed response/latency; release only the owned lock/session; verify healthy requests and database contents recover. Test baseline recovery even if capture fails. Do not claim pool saturation or flatCPU unless actually measured under this reduced load.

No model run until all three phases pass and a pre-repair evidence view excludes injection/recovery outcomes. Record metrics at sufficient dwell time rather than repeating the missing-metric mistake in cycle5 mixed capture. Prefer server/database wait evidence over merely a client timeout. If behavior does not reproduce, diagnose the setup; do not score an LLM failure.

Local initial bound: at most4CPU/6GiB for the reduced stack, no simultaneous local LLM, at most5minutes active fault, loopback-only published ports, automatic bounded lock release, and VM shutdown when unused. No paid compute or hosted inference. If these bounds cannot accommodate native application dependencies, stop and revise explicitly rather than start the full16GiB lab.

Scientific interpretation: this tests cross-codebase diagnostic feasibility and cause-versus-propagated-symptom attribution. Lock RCA is not novel; PRAXIS/RootCauseBench/R2Act overlap remains. Do not claim ARIA superiority from successful capture or an ordinary agent solving it. A candidate mechanism is now sourced and reproducible in principle, but **runtime admission is still pending**. No new diagnosis result or claim of safe autonomous remediation.

Budget unchanged:13 cycle5 hosted calls;2,436,978microUSD available under the original ledger; no VM started. No tests were executed this source-feasibility iteration. Next iteration should execute the bounded adaptation/admission, not another generic literature-only pass.
