# Cycle5 iteration19 — correlated telemetry through real fault and recovery

Question: are zero-trace application logs caused by logging outside the traced middleware boundary, and can a minimally adapted external application provide a valid full-journey evidence set? Alternatives: absent logging, collector failure, context propagation failure or middleware ordering. Acceptance: a supplied request ID appears in both gateway spans and application logs; then an independent fresh lock journey must reproduce failure/recovery and join every measured request across gateway/catalog/logs. No model calls.

The debugging skill guided an outer-boundary intervention: per-worker initialization retained, FastAPI auto-instrumentation disabled, and the existing OpenTelemetry ASGI middleware explicitly wrapped around the whole unchanged upstream application. This avoids overlapping inner FastAPI instrumentation and places the application's own timing/error logs within the request span. It is instrumentation repair for all future arms, not an ARIA RCA method. Installed versions unchanged from18.

Gateway-only probe `experiments/runs/cycle5-iteration19-gateway-probe-v1`: four workers,768MiB/1CPU, console exporters, readiness plus one tagged request. Both log records now carry nonzero trace IDs; tagged request log matches supplied trace ID. In18 the corresponding logs had zero IDs. Raw counter10 includes eight span objects and two logs, not ten spans. This supports middleware-boundary explanation; it does not resolve every single-worker CLI artifact from18.

Immediately proceeded to new isolated Compose project/store `aria-coroot-c5-i19`, capture `experiments/runs/cycle5-iteration19-coroot-v1`. Frozen adapter bytes mounted read-only; unchanged upstream application images reused, OTLP collector used. Old17capture and project not restarted. All raw source data and prior failed probes preserved.

Full capture23:28:00–23:29:06UTC:

| Phase | HTTP responses | Joined gateway/catalog spans | Request-correlated logs |
|---|---|---:|---:|
| Healthy |4/4 HTTP200|39|8|
| Locked |4/4 HTTP504|34|8|
| Recovered |4/4 HTTP200|37|8|

All12 measured request IDs individually have both gateway and catalog spans and at least one correlated log.110 joined spans are wholly within their respective phase windows;126spans and30logs total include startup/readiness. Gateway/catalog/recommendation metrics occur in every phase. Four database waiters observed during fault; no recovery blockers or owned fault session remained. Before/after product data unchanged; harness cleanup errors empty. This is one incident mechanism, NOT12 independent incidents or three new cases. Catalog request logs are not invented; correlated application logs come from gateway instrumentation.

Six cleanup-predicate Python tests passed; compilation and git whitespace checks passed. No full repository regression. Existing capture17/audit defaults retained, with an explicit project parameter for fresh runs; driver19 sets separate artifact/config/project paths. Audit source gained per-request fields while the running driver had already imported the previous module; its saved audit therefore has aggregate counts. A separate read-only post-run check verified every request's two-service and log coverage. Do not claim those new fields are present in saved audit19.

All running containers stopped; VM shutdown after capture. No prior benchmark VM startup, no local model, no API spend. Budget unchanged,13hosted calls this cycle.

Decision: admission now supports a cross-service trace/log/metric feasibility experiment. Next freeze a pre-repair projection with event-time cutoff; exclude recovery, scenario labels, injection controller, validation outcomes and scenario-history-as-culprit. Native observed database wait/query evidence is allowed but clearly distinguish legitimate observation from our evaluator's injector naming. Document missing online arrival timestamps, limited public source-history scope and developer exposure. Then ordinary-agent baseline before inventing an additional policy. This remains an adapted authored incident, not native Kubernetes reproduction, an untouched holdout, autonomous remediation or evidence of ARIA novelty.
