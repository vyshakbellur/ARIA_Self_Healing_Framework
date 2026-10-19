# Iteration 12/25 — frozen-policy expansion exposes failure to generalize

## Outcome

Four predeclared cases beyond the two tuning cases, unchanged policy modules and
settings: **0/4 native commit passes; 3/4 valid-answer first-failing-service hits**.
Seventeen calls were made, three diagnoses completed, and case-005 exhausted the
12000-byte conversation budget after three calls. All three returned diagnoses
blame native innocent-deploy decoys. The one no-code case is falsely blamed on a
commit; there are no unknown/no-code decisions among the three returned answers.

See the [artifact-generated table](../../experiments/runs/rootcausebench-expansion-003-006-analysis-v1/README.md)
and [prospective protocol](attribution-iteration-12-protocol.md). No cases or failed
outputs were removed/replaced. Native baseline counts on these exact four cases:
latest-commit 0/4, always-none 1/4, latest-deploy 0/4, earliest-deploy 1/4,
alert-service-deploy 0/4, scripted-RCA 0/4. These baselines have different evidence
access/runtime; this is a descriptive reference, not an equal-budget efficacy test.

## Important timing deviation

Although the process reported completion, the observed call span is **2032.94
seconds**, exceeding the planned 12-minute start-call window. Two calls have host
wall durations 950.04 and 980.43 seconds but provider-reported durations 6.46 and
6.50 seconds. This discrepancy is consistent with host suspension or scheduling
delay; the exact external cause is unverified. The existing monotonic start gate
and socket timeout did not enforce the intended wall-clock bound in this run.
Therefore do not claim timing-protocol compliance or use these data for speed
comparisons. Accuracy outputs remain preserved as exploratory results with the
deviation disclosed; they are not a clean confirmation run.

The interrupted task was reconciled from completed artifacts, not rerun. Later
heartbeat wakes do not count as additional iterations. No batch remains active.

## Failure diagnosis

- Case-003 (no-code truth): the model blames an error-message wrapping change for
  bad-record validation failures and proposes rollback. Five literal searches
  return no matches. This is false causal code attribution, not a missing hash.
- Case-004: the joined packet contains only a deployment for the alerting database.
  The model identifies the visible failing service but selects its decoy commit.
  Alert-service-only prefetch can focus attention on a downstream symptom and
  cannot substitute for propagation-aware investigation of upstream changes.
- Case-005: nine joined records occupy 6399 serialized response bytes; accumulated
  message serialization reaches 12090 bytes before the next call. Evidence that
  fits a per-response cap can still consume the conversation budget. No diagnosis
  is invented as a fallback.
- Case-006: the model blames a handler change and claims reflection-related decode
  failure. It cites a deployment snippet and full joined changes, but retrieves no
  matching logs. Hash/citation validity does not substantiate that causal story.

This does not show publication-worthy effectiveness. It identifies intertwined
retrieval, attention/attribution and resource-accounting limitations. No remediation
was executed; native exact-string remedy labels are not a safety assessment.

## Verification and next step

Policy modules were hash-checked against iteration 11 before inference. Exact
request-body hashes, prediction freeze and all output artifact hashes verify.
Two new tests cover fixed case/parity selection and policy-change rejection.
Full suite: **378 passed, 1 skipped in 22.89 seconds**. The testing-strategy skill
guided freeze checks; debugging separated budget exhaustion from the unexplained
wall/provider timing discrepancy; documentation preserves both negative outcomes
and the protocol deviation. Ledger: 12/25 complete.

Before further inference, add dual wall/monotonic deadline guards and post-response
elapsed checks. Retain late raw responses but mark them late, close the batch to
new calls, and test simulated clock/suspension jumps offline. Do not silently count
late answers as compliant. Then design a separately frozen acquisition experiment
that budgets initial context and does not restrict candidate discovery to the
alerting service; do not alter this frozen-policy expansion retrospectively.
