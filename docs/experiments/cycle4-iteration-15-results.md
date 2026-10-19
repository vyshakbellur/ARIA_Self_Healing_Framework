# Iteration 15: configuration-fault preflight and prospective reporting contract

## Decision and question

Keep the existing OpenTelemetry Demo for the next local configuration experiment.
Do not claim source-to-image attribution for its prebuilt frontend. Can a wrong
dependency endpoint produce a selective, reversible failure while leaving the
catalog data and application images unchanged? Source inspection supports a test;
the live effect is not yet demonstrated or admitted.

## Evidence inspected

Checkout `repos/opentelemetry-demo-2.2.0` is clean at
`b74a7bc7bbe66099c61951f42b24dab8b6f02d18`.
`src/frontend/services/ProductCatalog.service.ts` bypasses CurrencyGateway for USD
and invokes it for a nonempty other currency. `gateways/rpc/Currency.gateway.ts`
initializes its gRPC client from `CURRENCY_ADDR`. The product API awaits that path.
The locked Compose frontend sets `CURRENCY_ADDR=currency:7001`.

The existing image manifest pins the frontend digest but explicitly records no
source revision label. A release-name match is not proof of that checkout's exact
implementation inside the image. Treat inspected source as a candidate explanation;
runtime controls must verify the behavior. Rebuilding the entire frontend solely
to manufacture provenance is not justified for this configuration experiment.

## Prospective local capture protocol (before execution)

- Baseline: original frontend image and `currency:7001`; same product requested in
  USD and EUR. Verify actual prices, currency codes and successful responses.
- Treatment: change only frontend `CURRENCY_ADDR` to `product-catalog:3550`, a live
  gRPC endpoint implementing the wrong service. This tests endpoint configuration,
  not killing the currency service or injecting an arbitrary error log.
- Expected discriminator: EUR conversion fails while USD product lookup remains
  correct; product-catalog and currency image identities remain unchanged. Reject
  admission if both controls fail, baseline is unhealthy, or concurrent image/data
  changes explain the result. Do not assume the exact HTTP/gRPC status in advance;
  record it and check the observed failure path.
- Recovery: restore the original endpoint, recreate frontend only and verify both
  currencies again. A frontend restart alone is a competing explanation; include
  a baseline same-configuration recreate control before treatment.
- Capture timestamped configuration and container identities before each request
  phase, request-associated traces, application logs and pre/post business outcomes.
  Missing failed-request server spans may be expected for a wrong gRPC method;
  record missingness, never manufacture a currency-service span.
- Record the synthetic configuration history in an isolated experiment-owned Git
  repository before deployment; associate deployed config content with that history.
  Its commit is a configuration commit, NOT the unknown application-image revision.
- Freeze only baseline/control/fault evidence for diagnosis. Keep recovery outcomes
  evaluator-only. Do not label treatment/culprit in the model-facing packet. Preserve
  ordinary operational names, errors and configuration values rather than stripping
  valid clues to force a failure.
- Three paired requests per phase are checks within ONE fault cluster, not separate
  incidents. This authored development case cannot establish generalization.
- No hosted calls until admission and a frozen equal-evidence ordinary/checklist
  protocol. Existing $5 total cap and $2 evaluation reserve floor remain unchanged.
  Local VM only; restore config and stop VM after capture, including failed runs.

## Prospective output contract

`aria/investigation/operational_report.py` defines a separate future local-journey
contract; no previous runner, prediction, schema or score changed. It separates
canonical affected-service IDs from impact prose and one action category from its
explanation. Affected services means observed failing/degraded operations, not all
dependencies or every possible downstream consumer. Origin is reported separately.
Configuration causes may have a responsible configuration commit. Null commit means
not attributed, not proof of no change. Unknown cause remains distinct from an
identified non-code cause. An intervention requires a target, and commits must be
full SHAs when asserted. Proposed actions authorize no execution.

Categories are rollback_code, restore_configuration, repair_data, roll_forward,
restart, no_action and investigate. This local taxonomy is NOT the external native
grader taxonomy. No retrospective recoding or claimed native reproduction.
Schema validity does not establish correct evidence, attribution or safe repair.

Tests cover configuration commits, unknown attribution, prose in service-ID lists,
duplicate services, ambiguous action prose, missing targets, short SHAs, missing
citations and invalid inventories. Focused new/legacy regression:24 passed; full
suite:623 passed,1 skipped in24.11s. The
testing-strategy skill kept schema checks distinct from live admission and efficacy;
documentation made provenance limits and competing restart explanations explicit.

No model calls, no API cost, no VM startup in this iteration. Next: implement and
execute the bounded capture with the same-configuration restart control; evaluate
the protocol's predicted selective failure before any inference.
