# ARIA cycle 2: useful incident assistance

Authorized 2026-09-27: restart with 25 new substantive iterations, every 20 minutes,
including this design/preflight iteration as 1. Preserve cycle 1 and its frozen
results. This charter extends the September 26 scientific plan; its old remaining
seven-cycle schedule is superseded, not its validity requirements.

## Outcome, not architecture

Question: does ARIA help support engineers and developers reach a correct,
evidence-supported diagnosis and safe recovery faster than their usual tools or
an ordinary full-access LLM assistant? Agent architecture is a treatment, not an
endpoint. Faster model response alone is not faster incident resolution.

Support output: affected customer journey/cohort, scope, likely responsible team,
evidence, safe workaround or escalation, unknowns. Developer output additionally
includes implicated service/repository/deployed revision, causal mechanism, competing
explanations, minimal proposed fix and a regression test. Never imply a fix was
verified unless the disposable lab rerun passes operational and business checks.

## Repositories and why they add coverage

1. Primary controlled system: [OpenTelemetry Demo](https://github.com/open-telemetry/opentelemetry-demo).
   Reuse the local checkout at `repos/opentelemetry-demo-2.2.0`, inspected HEAD
   `b74a7bc7bbe66099c61951f42b24dab8b6f02d18`; verify dirty state and built-image
   provenance before use. Its frontend manifest includes React/Next.js. The official
   [demo documentation](https://opentelemetry.io/docs/demo/) and
   [flag documentation](https://opentelemetry.io/docs/demo/feature-flags/) support
   reuse for observable cross-service journeys and controlled faults. Existing flags
   are development controls, not hidden novel faults. Do not expose injection-oracle
   metadata as incident evidence or claim success from recognizing fault-switch names.
2. Secondary stack candidate: [Spring Petclinic Microservices](https://github.com/spring-petclinic/spring-petclinic-microservices).
   Adds Spring Boot/Cloud, gateway, discovery, configuration and database behavior.
   Its documented UI is AngularJS, not React: do not claim this repo supplies both
   target frontend and backend stacks. Pin and smoke-test before adoption; license,
   resource use and source-to-image consistency are entry gates. No new deployment
   has been performed in iteration 1.
3. External diagnostic confirmation candidate:
   [Cloud-OpsBench](https://github.com/LLM4Ops/Cloud-OpsBench). Use the independent
   incident/scoring corpus after an eligibility and leakage audit, not as proof of
   human time saved or of complete PR/flag evidence. Preserve native baseline/scoring.

Do not replace a repo merely because it is old. A repo earns inclusion by adding
mechanisms, stack diversity or independent incidents. Repo count is not sample size.
Do not split a monorepo into artificial repositories to claim multi-repo realism;
test actual service-to-repository ownership and wrong-repository distractors.

## Case matrix: symptoms are not causes

### Scope clarification: protocol-independent, not HTTP-centric

User clarification on September 27: 4xx/5xx were illustrative, not the product or
research boundary. Target adaptable incident investigation across REST/HTTP (POST
is an HTTP method), SOAP, GraphQL, RPC, messaging, browser and underlying infrastructure.
This is an extensibility objective, not a claim of validated support for every stack.
The examples below are an initial slice, not an exhaustive incident taxonomy.

Use protocol-specific adapters around a shared evidence/hypothesis/report contract:
customer journey and operation, symptoms, service/deployed identity, dependencies,
timing, scope/cohort, supporting/refuting observations, unknowns and verified recovery.
Retain native payload semantics alongside normalized observations; do not reduce all
errors to a generic status. In particular, assess SOAP faults, GraphQL field/resolver
errors and partial results, RPC status/deadlines, asynchronous delivery/retry/state,
and browser/business failures. Missing instrumentation must remain explicit.

Organize cases primarily by mechanisms: contract/serialization, identity/policy,
dependency failure, resource saturation, timeout/retry, configuration/deployment,
state/consistency, upgrade compatibility and business-logic defects. Instantiate selected
mechanisms across different protocols. Evaluate each adapter's extraction fidelity and
the investigator's causal accuracy separately. Hold out a protocol or implementation
when feasible to test transfer, rather than infer universal support from one demo.

Deterministic guardrails are required for read/write capabilities, source/version/time
provenance, schema/reference integrity, redaction, oracle isolation, budgets/deadlines
and explicit action approval. These checks cannot by themselves establish causal
truth. Keep hypothesis assessment and independent outcome validation separate. A
proposed remedy must pass a reproducer plus operational/business regression checks
in the isolated lab; production action is not authorized by a successful diagnosis.

Evaluate model scaling explicitly: a fixed small model, a fixed larger available
model, and a bounded escalation policy on matched cases with equivalent evidence
access. Freeze the routing policy on development data; use missing/conflicting
evidence, failed checks and task complexity rather than self-reported confidence
alone. Report routing frequency, accuracy/coverage, unsafe recommendations, runtime
failures, context truncation, latency and total inference cost including escalations.
Separate model-family/size effects from context-window and retrieval-budget effects.
Scaling also includes concurrent incidents: isolate per-incident state, enforce
aggregate resource limits/backpressure and test cross-incident evidence leakage.
Do not add agents or parallel inference beyond local memory/runtime constraints.

Implement one end-to-end adapter slice first, then a second protocol to test the
shared contract; do not build nominal adapters for every technology without tests.
The existing cycle limit and call budget are unchanged. This clarification is not
a new completed experiment and does not increment the iteration counter.

These are proposed injected mechanisms, not claims about existing bugs or universal
HTTP behavior. Actual status depends on the configured application/gateway. Record
browser, HTTP, gRPC and asynchronous observations independently.

| Observed symptom | Mechanisms to contrast | Evidence needed | Customer-facing verification |
|---|---|---|---|
| 400 / 422 | Invalid client input versus serialization/validation regression | Request schema, redacted payload, deployed frontend/backend diff | Valid request succeeds; invalid input remains rejected |
| 401 / 403 | Expired credential versus issuer/audience, authorization or gateway regression | Sanitized auth metadata, configuration and policy versions | Authorized user succeeds; unauthorized user remains denied |
| 404 | Truly absent resource versus changed route/base path or stale frontend asset | Gateway rules, browser request, deployment/asset versions | Expected journey resolves; missing resource stays missing |
| 409 | Expected concurrency conflict versus duplicate retry/idempotency defect | Request IDs, transaction events, retry code | No duplicate charge/order; legitimate conflicts retained |
| 429 | Legitimate quota versus retry storm or incorrect tenant limit | Cohort rate metrics, retries and limiter config | Recovery without bypassing other tenants' protection |
| 500 | Local code failure versus propagated dependency or schema problem | Exception/source span, traces, schema/deployed revisions | Regression test plus correct stored state |
| 502 / 503 / 504 | Bad upstream response, unavailable service or timeout; several underlying causes | Gateway logs, dependency spans, readiness, resource/config evidence | End-to-end success and latency, not only health endpoint |
| No HTTP response | DNS/TLS/connection failure or client crash | Network/config events and browser telemetry | Real client completes journey |
| HTTP 200 but wrong result | Pricing/eligibility bug, stale cache, fallback hiding error | Business assertions, cohort/flag state, data lineage | Correct price/state, not simply fewer errors |
| UI or async failure | React hydration/runtime problem, asset mismatch, queue lag or duplicate consumption | Browser/source maps, build hash, events and consumer state | Rendered interaction or eventual business result correct |

For each family include healthy behavior, innocent recent changes, missing evidence,
and a relevant competing cause. Include mixed-version rollouts and flag-cohort
differences. Avoid a full Cartesian product of status codes, repos and models.
Prioritize executable representative families, then stratify external cases.

## Upgrade experiment protocol

Pin a known-good version and candidate upgrade; preserve lockfiles, manifests,
release notes and deployed image hashes. Reproduce the same workload before/after.
Include upgrades that do not break anything and unrelated contemporaneous commits.
Attribute the fault to the demonstrated compatibility mechanism, not recency.
Candidate mechanisms include serialization/security/configuration compatibility on
Spring Boot and browser/rendering/API-contract behavior on React/Next.js. These must
be reproduced before becoming labeled cases; do not invent upstream regressions.
Build failures and incidents in a deployed service are different strata.

Test both rollback and a forward fix where feasible. Rollback is not automatically
safe after schema/data changes. Disabling a flag must preserve a declared business
invariant. Proposed fixes run only inside isolated local benchmark resources.

## Measuring benefit to people

Automated phase: supported diagnosis, correct owner/repository, false code blame,
abstention, safe tested recovery, completion failures, total calls/tokens and elapsed
time. Measure time to correct result, not merely first answer. Retain unresolved
incidents in denominators and time-to-event analysis. Report context acquisition cost.

Human phase: recruited consenting support/developer participants, randomized and
counterbalanced tasks, comparable but non-repeated incident variants to limit learning.
Compare (A) ordinary tools, (B) ordinary full-access LLM assistance, and (C) ARIA.
Hold evidence access comparable; stratify experience and role. Reviewers adjudicate
correct diagnosis/recovery independently of treatment where feasible. Measure time
to correct escalation and verified recovery, active work, wrong actions, handoffs and
confidence calibration. Account for participant and incident clustering; determine
sample size from pilot variance rather than inventing a participant count.

Primary time-saved contrast: baseline minus assisted time to the same correct endpoint,
with uncertainty and unsuccessful tasks retained under a declared time limit. Human
recruitment is an external dependency, not authorized outreach in this cycle. Without
participants, label results system efficiency/operational proxies, not developer time
saved. In the lab, integrate affected simulated users over disruption duration and
count failed journeys; do not call this measured real-customer time savings.

## 25-iteration execution queue

1. Charter, repository fit, failure taxonomy and preflight (this turn).
2–5. Evidence contract, label barriers, ownership/deployed revision joins and executable
paired upstream-data/downstream-code vertical slice; targeted tests each iteration.
6–9. Browser/upgrade and intent/flag cases, business invariant/recovery checks.
10–13. Matched full-access baseline, stable inference gate and bounded mechanism pilot.
14–17. One-factor comparisons, failure analysis and independent review; retain simpler
design absent evidence for added complexity.
18–21. External eligibility/split audit, native baseline adapter and frozen bounded
replication as capacity permits. New holdout labels remain out of development.
22–24. Artifact-generated analysis, robustness and human-study-ready task package.
25. Audit, limits, user-value report and automatic stop regardless of result.

This is a dependency-ordered queue, not a promise that each phase finishes on schedule.
Each substantive iteration records protocol, changes, tests, outcome and next step.
Unchanged blocked wakes do not count. Preserve failures; never iterate until significant.
At most 24 local inference calls per iteration (600 over the full cycle, zero used in
iteration 1). A 400-case two-arm study already needs at least 800 calls if single-call;
tool loops need more. Do not promise that full confirmation fits this cycle. No paid
models, private uploads, production writes, participant recruitment or submissions.

Runtime gate: Ollama inventory/ps responsiveness is not inference readiness. Predeclare
a small fixed smoke workload and strict existing wall-clock deadlines before any batch;
retain failed attempts and pause inference after repeated runtime failure. Avoid running
the benchmark VM with large local models. Continue useful implementation and offline
testing when inference is blocked; pause scheduling if no safe productive work remains.

## Iteration 1 outcome

Created this charter and a separate cycle-2 ledger; the original ledger remains intact.
Inspected official repository/docs and existing local checkout. Ran deadline,
evidence-mechanism and deployed-change tests: **28 passed in 3.36 seconds**.
Ollama `/api/ps` responded with no loaded models. Docker CLI exists, but default
daemon is unavailable; `docker context ls` lists only default. Existing smoke script
expects `colima-aria-benchmark`, so benchmark runtime/configuration needs reconciliation
before a deployment. No inference, image pulls, VM starts or new RCA results this turn.
Next: implement/test the missing evidence contract and inspect the existing Colima lab
state without deleting or rebuilding prior artifacts.
