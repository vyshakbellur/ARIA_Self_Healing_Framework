# Local container benchmark: installed and verified

## Environment

User authorized local container setup on 2026-09-22. Installed Homebrew Colima
0.10.3, Lima 2.2.0, Docker CLI 29.8.1 and Compose 5.5.1; VM Docker server 29.5.2.
Created isolated profile `aria-benchmark`, context `colima-aria-benchmark`, 3 CPUs,
5 GiB RAM and a 40 GiB data disk. No login service was installed. Default Docker
context was not activated and SSH config modification was disabled. Only the
pinned demo source and ARIA local-benchmark directory are shared with the VM.

Source: OpenTelemetry Demo 2.2.0, commit
`b74a7bc7bbe66099c61951f42b24dab8b6f02d18`, Apache-2.0, in
`repos/opentelemetry-demo-2.2.0`. Upstream checkout remains clean.

Runtime configuration and evidence:
`experiments/local-benchmark/otel-demo-v2/`.
All 22 images are locked to pulled OCI digests in `compose.locked.json` and
`images.json`. OCI labels are metadata assertions, not signed attestations. Most
application images lack Git revision labels; release-tag/source matching is NOT
yet independently verified. Build/attest the services changed in future code
experiments before claiming exact deployed-source correspondence.

## Adaptations and startup diagnoses

1. Release's minimal Compose file includes product-reviews without PostgreSQL and
   an obsolete catalog-products directory mount. The v1 attempt is preserved.
2. v2 starts from the full release configuration, removes optional Kafka/accounting/
   fraud flows, Grafana, OpenSearch and the flag editor; explicitly disables checkout
   Kafka publishing. PostgreSQL, reviews and the local mock-LLM remain present.
3. Application OTLP is stored as JSONL and exported to Jaeger/Prometheus. No host
   filesystem or Docker socket is mounted into the collector. No hostmetrics or
   container-stat metrics are claimed. File exports rotate; snapshot before restarts
   or rotation when preserving an experiment. No production credentials are used.
4. Publish only loopback ports 18080 (shop), 16686 (Jaeger) and 19090 (Prometheus).
   Disable automatic load generation and container restarts. Jaeger is capped at
   400M. Other limits initially followed upstream.
5. Readiness v1 caught the mock LLM exiting 137 with Docker `OOMKilled=true` at
   50 MiB. A separate `compose.resources.yaml` raises ONLY that service to 256M.
   This mock Flask service is not ARIA's Ollama diagnosis model.

## Verification

`readiness-smoke-v2/report.json`: all 22 services running; shop, product list,
single-product, Jaeger API and Prometheus readiness HTTP checks pass. Nonempty
application logs, metrics and traces are snapshotted with hashes. This does not
establish every business path or service's telemetry coverage.

`catalog-fault-smoke-v1/verified-report.json`: 30 controlled product requests.

| Phase | Target product | Control product |
|---|---|---|
| Baseline | 5/5 HTTP 200 | 5/5 HTTP 200 |
| Fault flag enabled | 5/5 HTTP 500 | 5/5 HTTP 200 |
| Flag restored | First HTTP 500, then 4 HTTP 200 | 5/5 HTTP 200 |

The initial recovery failure is retained; immediate perfect recovery was NOT
observed. The flag file is restored byte-for-byte. Every request ID is present in
traces containing frontend and product-catalog. All three OTLP signal snapshots
are saved; snapshots can include unrelated startup/health traffic. Request traces
are observed paths, not a newly inferred architecture map.

This is an upstream feature-flag failure, not a code change, diagnosis score or
model-chosen mitigation. The predeclared protocol is
`container-catalog-smoke-protocol-v1.md`. Fault-control names and metadata must be
handled prospectively to avoid trivial injection-label leakage in model inputs.

## Resume and stop

Run from the ARIA repository root. VM shutdown preserves installed images and
container data; do not use `down -v` or delete the profile to pause it.

```sh
colima start aria-benchmark --activate=false --ssh-config=false
DOCKER_CONTEXT=colima-aria-benchmark docker-compose \
  -f experiments/local-benchmark/otel-demo-v2/compose.locked.json \
  -f experiments/local-benchmark/otel-demo-v2/compose.resources.yaml \
  -p aria-otel up -d --no-build
colima stop aria-benchmark
```

Collection and inference should run sequentially on this 16 GiB machine; concurrent
local model workloads and the 5 GiB VM caused memory pressure during final checks.
Other local model processes were not interrupted. Immutable evidence snapshots
remain available without the VM. The live telemetry files are not frozen artifacts.

## Next gates

- Import the supplied service inventory/configuration and upstream architecture
  into incident retrieval; never equate Compose startup dependencies with call flow.
- Normalize captured OTLP into source-linked request evidence, preserving missing
  signals and timestamps; separate fault-controller/evaluator metadata.
- Build one changed service from pinned source with recorded image/source provenance;
  reproduce a genuine code or configuration defect plus unrelated-change controls.
- Fix the failed diagnosis workflow using healthy/unknown interface controls and
  bounded read-only investigation before comparing model sizes or scaling incidents.
- No publication-grade diagnosis or developer-time improvement has been demonstrated.
