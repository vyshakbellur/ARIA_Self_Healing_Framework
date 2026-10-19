# Cycle4 iteration22 — exposed DNS retry, recovery not exercised

## Outcome

Case010 produced a primary-correct non-code DNS diagnosis in four model calls,
nine evidence calls, 20.786 API seconds and estimated $0.049503. Every batch had
at most three calls, so **the recovery hypothesis remains untested by this live
run**. The earlier tool-cap failure remains an end-to-end failure in iteration20.
This retry is not a new incident, held-out replication, or measured treatment effect.

## Design and acceptance

Competing explanations: a solvable incident blocked by a brittle harness, versus
an incident the agent cannot diagnose within these limits. Same public evidence,
prompt, schema, model and resource limits; only opt-in excess-batch rejection
changed. The prospectively saved spec required an excessive batch followed by
successful bounded replanning to demonstrate recovery. No such batch occurred.
Stochastic variation alone can explain the changed trajectory. No additional retry.

Artifacts: `experiments/runs/cycle4-iteration22-recovery-v1`. Source, spec and
catalog saved before calls; predictions frozen before grading. Old artifacts intact.

## Evidence and operational review

- Status feed identifies degraded CoreDNS/upstream resolver; returned log matches
  show upstream unhealthy and SERVFAIL. Separate email/recommendation DNS failures
  support shared dependency rather than payment-only failure. The payment/checkout
  trace has matching trace IDs and parent links; no invented cross-trace propagation.
- Diagnosis appropriately leaves the reason for resolver unavailability unknown.
  It did not inspect commit diffs, so excluding every conceivable code cause is
  stronger than its investigation supports; the direct infrastructure evidence makes
  the non-code conclusion plausible, not an exhaustive causal proof.
- It suggests platform escalation and conditional alternative resolver use. This
  resembles the canonical `escalate-upstream` intent, but is not exact category
  compliance. Resolver changes require checking private-zone resolution, routing
  and policy; the answer says validate first and reports no executed change.
- `first_failing_service` names DNS infrastructure rather than the expected
  `paymentservice`. Blast-radius entries mix service IDs and prose and include the
  first-failing service. These are material reporting-contract defects despite a
  primary native score of1.0. Native secondary service/action matches and blast
  Jaccard are all zero; do not interpret Jaccard0 as no semantic impact overlap.
- The status feed includes a10:58 mitigation update, after the10:41 alert. This is
  a canonical frozen-window diagnosis, **not an alert-time diagnosis**. Do not claim
  early discovery or time saved from information supplied later in the incident.
- Metrics search returned baseline-only fragments; agent stopped voluntarily with
  tools available. Recovery of error rates is proposed verification, not observed.

## Delivery audit limitations

All returned text matches immutable source bytes. The reused automated citation
parser recognizes `chars`/`offsets`, not this answer's `characters`, and therefore
reports zero parsed ranges. Zero is not a citation pass. Manual review confirms
the eight cited ranges were delivered: status0–804; logs8344–8517 and8764–8958;
traces0–1846; patterns0–1712; alert0–349; deploys0–538; flags0–353.
Citation delivery does not itself prove causal entailment.

## Budget and decision

Four hosted attempts; cumulative cycle4 attempts56. Total estimated API spend
$1.304555, unresolved reservations$0.13, available$3.565445 of the original$5.
No VM, repair or local inference used. Iteration21's655-pass/1-skip suite covers
the recovery runner; no new test-count claim for this orchestration-only script.

Continue with prospectively clarified canonical semantics for every comparator,
not another case010 retry. Use explicit service identifiers, downstream-only blast
radius and short action categories with reasoning separate. Also report decision
time/evidence-window limitations. These are baseline validity corrections, not ARIA
novelty. A comparative contribution remains unestablished; hard stop28 unchanged.
