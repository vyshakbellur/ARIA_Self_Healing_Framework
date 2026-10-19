# Supplied-architecture incident replay v1: quality gate failed

## Completed engineering slice

Added a committed architecture.md / explicit service-map reader, deployed-source
retrieval, paired incident packets, a two-endpoint actual HTTP replay, local model
execution and artifact verification. No trace-derived topology is constructed.
All previous frozen experiment inputs/results remain unchanged.

Source: `aria/investigation/{architecture_context,incident_packet,replay}.py`.
Runner: `scripts/run_incident_replay.py`; verifier: `scripts/analyze_incident_replay.py`.
Protocol: `incident-replay-protocol-v1.md`.
Artifacts: `experiments/runs/incident-replay-development-v1/`.

## Observation and execution results

Four authored development scenarios produce actual loopback HTTP observations.
The code regression fails only eu/mobile checkout; its predesigned rollback restores
all cohorts. The outage/no-change, unrelated-deployment and healthy controls pass
the collector's expected-behavior tests. No real personal data or production access.

Eight local Gemma 3 4B calls completed with valid output structure and reference
existence checks, but **0/8 root-service answers match evaluator truth**. Both
conditions score 0/4. Full context does not recover the causal pricing commit in
case 1. All full-context noncausal controls have null commit attribution (3/3),
but their root-service/healthy judgments still fail. No repeated trials, statistical
significance, external validity or time-saving claim follows.

The verifier checks saved source hashes, observation/label hashes, exact prompts,
matching telemetry between conditions, raw answer equality, scores and model digest
stability. See `verified-analysis.json` for per-row numbers. Calls took 24.8–40.3s;
input counts were 3,548–4,915 tokens, below the configured 16,384-token context.
This does not establish a context-capacity failure or explain the model's errors.

## Qualitative error inspection

In case 1, full context includes the producer's changed return field and the
consumer's unchanged access. The model nevertheless blames checkout and says the
pricing change does not directly cause the KeyError. It suggests adding a default
or fallback amount. This masks a price-contract violation and is not an acceptable
verified fix. The telemetry-only response makes a similar suggestion.

The outage responses blame checkout despite citing pricing unavailability. The
healthy control also receives a non-null root-service prediction. These failures
require analysis of task comprehension, healthy/abstention behavior, output-schema
behavior, evidence use and model capability; do not attribute them to model size
or enum ordering without controlled follow-up.

## Next iteration (not executed)

1. Separate observable failure location, suspected origin, mechanism and unknown
   state in the response contract; add healthy/null and known-origin interface
   controls before operational inference. Preserve v1 results unchanged.
2. Compare direct summarization with a bounded investigation that asks for the
   next read-only check, retrieves the relevant deployed function/API contract,
   and revises hypotheses against contradictions. Citations alone are insufficient.
3. Use existing source/API contract tooling where available. Require proposed
   mitigations to preserve business invariants (such as correct price), not merely
   suppress exceptions. Model advice is not automatically executed.
4. Compare models on the complete workflow, including healthy/abstention and
   misleading-change controls, at matched evidence/tool budgets. Context capacity,
   parameter count, tool reliability and latency are separate variables.
5. Move collection to the pinned OpenTelemetry Demo container lab authorized by
   the user, then create versioned code/config change incidents and no-change
   controls. Do not treat a feature-flag-induced fault as a deployed code regression.

This is progress on the original product objective, but the diagnostic quality
gate is explicitly failed. The implementation is not publication-ready.
