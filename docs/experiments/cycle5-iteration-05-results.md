# Cycle5 iteration5 — cost and native reproduction feasibility gate

Question: can the proposed matched navigation diagnostic and a canonical PRAXIS deployment proceed safely under current resources? Alternatives: sufficient existing budget/hardware, a prospective smaller experiment, or a lighter baseline/replay route. Acceptance requires both arms' declared caps fitting development allocation and native deployment requirements fitting a reasonable local resource envelope. Read-only inspection; no credentials read, inference, installation or deployment.

## Budget gate: proposed pair deferred

Live ledger remains2,140,835microUSD estimated actual,130,000 unresolved reserves and2,729,165available. Preserving cycle5's1,500,000evaluation allocation leaves1,229,165for development. Two legacy750,000per-arm caps total1,500,000:270,835above that allocation. The runner also retains a2,000,000remaining floor and350,000per-request reservations. Historical low observed costs do not guarantee two complete trajectories under those bounds. No request was sent; no floor/reservation was bypassed.

OpenAI Docs skill used to verify the [official model page](https://developers.openai.com/api/docs/models/gpt-6-sol), searched then opened September30. Listed short-context standard rates are$2 input,$0.20 cached input,$2.50 cache writes and$10 output per million tokens. The existing settlement estimate of$2.50 per million for all input is conservative for these categories. No claim that estimated ledger charges equal provider billing; model-page availability is not an account-access check.

Decision: do not complete model-routing work merely to run an unaffordable declared protocol. Routing/fake-model preflight remains incomplete, not passed. A prospectively reduced equal per-arm cap or tighter verified reservation could be feasible, but changes the protocol and requires implementation/testing. The$270,835microUSD shortfall is against our chosen development allocation, not an exhausted user$5 limit. Defer rather than request more spending before establishing stronger benchmark feasibility.

## PRAXIS native deployment gate

Read the released archive in memory from [version19247887](https://doi.org/10.5281/zenodo.19247887), verified MD5 `8da2e642753b810a10145a5385df96e5`; no extraction or execution. Inspected ITBench-lite SRE/local-cluster README and separately read the complete PRAXIS README after an initially truncated broad listing.

ITBench-lite documentation recommends16CPU cores/32GB RAM, tested on32cores/64GB RHEL; its Mac setup allocates16cores/32GB to Podman. Host `sysctl` reports10CPUs and17,179,869,184bytes RAM (16GiB). Only colima/docker were found by the scoped command lookup; kind,kubectl,helm,podman were not on PATH. These observations argue against launching the full stack here; they do not prove it could never run with reduced resources.

Native stack includes Kubernetes, Prometheus, OpenSearch, Jaeger, ClickHouse, dependency-monitor/Neo4j and Astronomy Shop. Thirty fault scenarios are listed. PRAXIS consumes live graph/telemetry services, not the current frozen RootCauseBench interface. README describes preprocessed source analysis and entity/reasoning outputs; exact-commit evaluation is not automatically its native endpoint. The artifact states its large-scale evaluation pipeline is not included. Reproducing the released small benchmark must be distinguished from reproducing all published results.

## Decision and next step

No full PRAXIS deployment on this host now; no paid compute authorized. Inspect lighter native EviRCA execution/data requirements and existing local code/history/deployment capabilities next. A captured-service replay may be an explicit adaptation, never a native reproduction. Need a useful end-to-end research setting before spending remaining budget on one more snapshot result.

Cost0 hosted calls/0 local inference. No new regression run or code modification this iteration; last suite688passed1skip. Cycle4 artifacts and all reservations unchanged. This is a failed feasibility gate with a justified pivot, not a successful diagnosis experiment.
