# Prospective development diagnostic — not confirmatory efficacy

Status: deferred at iteration5 cost preflight. Two legacy750000microUSD arm caps exceed the1229165microUSD development allocation by270835. Routing preflight remains incomplete. A revised prospective equal-cap policy or tighter verified reservations is required before execution; no automatic floor change. Final execution spec must freeze source/prompt/model settings and cost policy. No model run authorized by this file alone beyond the existing campaign resource bounds.

## Question

Does whole-record commit navigation improve culprit-diff retrieval under the existing budget, or is the failure predominantly budget/selection/reasoning? Use already exposed case015: both historical agents missed the culprit diff. Selection is explicitly failure-driven development, not random or held-out. Case014 remains a stress case, not silently substituted if015 is unfavorable.

## Minimal first comparison

Two fresh ordinary-agent trajectories on identical case015 visible evidence, model/inference/report settings, turn/call/context limits and conservative spend bounds. Arm A uses existing catalog/read/search; arm B adds commit_page/commit_record. Keep other prompt instructions identical, apart from required tool descriptions. Both retain unrestricted raw navigation. Do not inject deployment-selected records automatically or preselect a culprit. Preserve historical trajectories separately, not as the only control. Randomize execution order in a frozen specification before calls, preserve failures and do not automatically retry.

Primary diagnostic endpoint: whether the model actually received the complete canonical culprit diff before finalization. Evaluator truth is permitted only in post-freeze scoring and never in retrieval/ranking. Secondary: exact attribution, support rubric, abstention, delivered evidence bytes, total model input/output tokens, calls, cost, end-to-end runtime and stop reason. Log complete delivered evidence, not only hashes. One trajectory per arm is feasibility only; it cannot establish reliable treatment effect or novelty.

## Interpretation and follow-on gate

- B retrieves the diff and succeeds while A misses it: supports testing navigation further, not superiority on independent incidents.
- Both retrieve but fail: inspect causal reasoning/evidence sufficiency; do not build a larger index.
- Both miss: evidence selection remains unresolved; use visible-only selection audit before more inference.
- Both succeed: strong baseline may already suffice; no need to manufacture a deficit.
- Provider/tool/report failure: classify separately, retain in results, no automatic success-seeking retry.

A larger context budget is a separate possible diagnostic factor, not bundled into B. Any later budget arm requires new prospective specification, current pricing and enforced request bounds. An oracle snippet is only an explicitly labeled upper bound if it resolves a remaining ambiguity; never a reported deployable score. No full factorial sweep by default.

## Preflight gates

1. Expose only request routing through the verified session; add strict tool schema/argument routing and offline fake-model integration tests. Current adapter integration alone does not complete this gate.
2. Verify pricing/model availability and budget conservatism using official sources; original$5 cap and unresolved reservations stay intact. Prove that both complete trajectories fit the allowed development allocation while preserving evaluation reserve; otherwise stop paid execution.
3. Freeze unique cycle5 request IDs, source hashes, prompts/schema, order, input availability and empty output destination. Existing runner accepts only cycle4 prefixes: implement a prospective new runner or carefully tested parameterization without changing frozen historical copies.
4. Reconcile active work and credential capability without printing keys; only public data.

Native PRAXIS/EviRCA reproduction and full-repository case admission proceed as separate scientific prerequisites. A successful navigation diagnostic neither substitutes for them nor makes ARIA publication-ready.
