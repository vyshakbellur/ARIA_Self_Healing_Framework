# Cycle 2 iteration 7 completion

Run: `experiments/runs/cycle2-iteration07-claims-v1`. Six calls completed: two smoke,
then four matched diagnoses. Neutral baseline and claim-schema arm each scored
**1/2 origins correct**. No retries. 86 focused tests passed (23 claim/runner/deadline,
63 executable/snapshot/envelope). Previous artifacts unchanged.

Claim arm: 1/2 cases had all four fixture-specific claims correct; **0/2 origins were
consistent with their own component-compliance fields**. In case-a, rejection of
negative data was wrongly marked noncompliant even though the origin happened to be
correct. In case-b, all four claims were correct, but the answer still named producer
instead of the noncompliant validator. Thus fact extraction, logical consistency and
correct attribution are empirically different endpoints even in this tiny control.
Reference validity remained perfect but did not imply entailment or causal support.

Implementation caveat: request serialization uses sort_keys=True. Schema properties
therefore appear alphabetically on the wire, not necessarily in the intended
claims-before-origin sequence. This experiment tests extra typed fields, NOT a
verified claims-first reasoning procedure. The predeclared phrase “then origin” was
not enforced; report this limitation rather than claiming staged reasoning failed.
The scorer uses the fixed fixture's request=2/positive-quantity rule and is not a
general purpose guardrail. It only scores, never repairs, raw predictions.

Next: isolate output ordering/staged decision as its own treatment, verifying exact
wire schema and returned field order; retain the same evidence/model/budget. Add a
schema-order assertion before inference. A separate model-size check can follow if
the failure persists. Avoid further broad benchmark expansion until this simple
mechanism is understood. No mitigation or human-benefit claim is supported yet.
