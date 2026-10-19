# Cycle5 iteration17 — real external-source lock journey

Question: does the reduced Coroot sc06 mechanism produce an independently observable downstream database cause and reversible gateway symptom? Competing explanations were a broken deployment, actual lock contention, or incidental timeout without a database blocker. Acceptance required healthy baseline, observed waiting/blocking sessions during failures, restored responses after owned-session release, and unchanged product data. This is runtime admission, not model evaluation.

Implemented isolated `aria-coroot-c5` Compose project in a new `aria-coroot` VM (4CPU/6GiB/20GiB disk). Prior benchmark VM stayed off. Original application sources remain unchanged at pin585c45a7bffdcfe5398776c171aad6ddac869931; an explicit ARM Go build recipe replaces the upstream amd64 recipe. PostgreSQL and collector images are digest-pinned; application base tags/dependency installation are not completely hermetic. Runtime image IDs and recipe hashes are recorded. Native Kubernetes operator recovery was not reproduced. Fault was independently bounded by110-second sleep and120-second statement timeout, and explicitly released earlier by exact PID/application-name/backend-start predicates.

Fresh artifact: `experiments/runs/cycle5-iteration17-coroot-v1`. Actual run22:37:32–22:38:55UTC:

- Baseline4/4 HTTP200, fault4/4 HTTP504, recovery4/4 HTTP200.
- Four catalog sessions observed waiting on locks during fault; no recovery blockers or owned fault session remained.
- Product database row unchanged before/after. No cleanup errors reported by harness.
- Offline audit:12/12 request trace IDs joined to37 catalog spans, all wholly within their phase windows;47 total spans include startup/readiness.
- Catalog and recommendation metric points present in every phase. No claim of pool saturation or CPU behavior.
- Important gap: no gateway spans; only4 startup OTLP logs, zero phase-local/request-correlated OTLP logs. Container stdout DOES contain four gateway upstream-timeout errors and PostgreSQL query-cancellation errors. Log absence is an OTLP coverage gap, not absence of all operational logs. Correlation via trace ID remains absent for those stdout records.

The testing-strategy skill separated cleanup unit checks from runtime integration and full-journey checks. Six targeted Python tests passed for owned-session predicate validation. No full repository regression executed this iteration. `scripts/cycle5_audit_coroot.py` preserves input data and writes a separate exclusive-create audit. Existing artifact was not overwritten.

All five owned containers stopped. Application exit codes were137(gateway),2(two Go services),0(database/collector); do not describe this as graceful application shutdown. VM shutdown confirmed22:40:29UTC; volume preserved. Shutdown behavior needs separate review if reused. Original aria-benchmark VM was not started.

Decision: mechanism reproduced, but do NOT advertise complete cross-service multimodal coverage or run a paid comparison yet. Next diagnose gateway instrumentation/export and source logging behavior; compare exporter setup versus multiprocess startup versus missing request logging before choosing any change. Preserve this capture asv1. Any changed capture must be fresh with explicit adaptation metadata. Then create a pre-repair view excluding scenario labels, injector commands, recovery outcomes and provenance-as-culprit confusion. Operational SQL evidence is legitimate, but scenario metadata is evaluator-only.

Scientific status: externally authored mechanism adapted locally, developer-exposed, not a held-out natural production incident. No new model result, method advantage, autonomous repair or human-time-saving claim. Prior ordinary-agent successes still argue against manufacturing an extra ARIA policy without a demonstrated failure. Hosted calls remain13 this cycle; no new API spending; original budget unchanged.
