# Iteration 2/25 — decoder repair does not repair causal reasoning

## Outcome

Completed eight scheduled local inference calls: two matched fault cases, two
acquisition policies, Gemma3:4b and Gemma3:12b. No retries or transport failures.
The worst-case protocol ceiling was 24 calls; original-control 12B was deliberately
deferred rather than exceed that ceiling. No VM, paid API or remediation ran.

The [generated current results](../../experiments/runs/attribution-iteration-02-summary-v1/README.md),
[4B decoder-only comparison](../../experiments/runs/attribution-iteration-02-gemma4b-analysis-v1/README.md)
and [12B decoder-only comparison](../../experiments/runs/attribution-iteration-02-gemma12b-analysis-v1/README.md)
are reconstructed from hash-verified artifacts. Old scores and files remain
unchanged. The v2 decoder source exactly matches iteration 1. Initial requests
match their respective v1 baselines except decoder format; model digests, input
packets, prompts, options, budgets, planner and scoring are unchanged.

## Findings

- **4B deterministic:** two valid origin hits and two exact causal-commit hits.
  Previously one diagnosis was rejected for an invalid hash. Both raw origins
  were already correct under v1. Thus strict-origin improvement from one to two
  is validation/reference repair, NOT a new localization capability.
- **4B model-selected:** zero accepted diagnoses, zero origin hits, no tool
  requests. Both answers claim healthy despite observed request errors; v2 fixes
  the schema's internal healthy consistency but the semantic validator correctly
  rejects these contradictory claims. Do not count a schema-valid response as
  a valid incident diagnosis.
- **12B, both policies:** one of two origins and zero causal commits, unchanged
  from v1. All four raw response texts are byte-identical to their respective
  prior answers, despite new inference calls and a changed decoder. This supports
  the narrow conclusion that the decoder repair does not address these errors.
- **Acquisition:** no model-selected tool requests on either model. Deterministic
  collection performs four checks per case. A correct checkout answer from
  identical initial observations is not proof of discriminating investigation.

The analysis now explicitly separates pre-validation raw status/origin correctness
from strict end-to-end correctness. This adds a descriptive metric to new reports;
it does not rescore old published tables. No-code counts are 0/0 because this pair
contains no no-code or healthy controls. Do not interpret that as zero false-blame
risk: iteration 1 retained accepted innocent-change blame.

## Explanation and action audit

4B's pricing answer calls the changed producer implementation the contract and
proposes updating checkout. It does not resolve the conflict with the supplied
architecture's amount contract; the proposed compatibility change was not tested.
Its checkout answer still suggests default values and misses a clear explanation
of the deletion. Correct origin/commit fields do not establish a safe fix.

12B's pricing answer explicitly describes the producer contract change, suggests
reverting it, then labels checkout the origin and leaves the commit null. Its
checkout answer describes the deleted amount field and a relevant rollback but
still leaves the causal commit null. Both confuse successful pricing HTTP metrics
with evidence of functional contract correctness. No post-hoc narrative rescoring.

The earlier live interface controls (`diagnose_incident_interface.py`) request
given-answer diagnostic JSON through /api/generate. They do NOT test choosing a
tool request or completing a retrieve-then-answer exchange in the /api/chat loop.
Therefore zero tool use cannot yet be attributed solely to incident reasoning.
Add a separate live action-interface positive control before claiming autonomous
investigation capability; scripted unit clients do not close that gap.

## Verification

The testing-strategy skill kept contract and real replay checks separate from
LLM accuracy; the documentation skill kept generated tables linked to immutable
evidence. Thirty focused preflight tests passed. Two additional analysis tests
verify raw metrics retain status/origin requirements and do not count unknown or
missing answers as healthy hits. Final full suite: **303 passed, 1 skipped**,
42.74 seconds. Collection hashes, E1–E5 functional equivalence and exact initial
request equivalence passed. Both runs and both decoder comparisons audited;
before/after model digests were unchanged. This is not continuous model attestation.

## Decision and next iteration

Keep v2 experimental and v1 default. The design-board intuition is not disproven,
but evidence availability, output validity, causal entailment and safe action are
distinct requirements; the current implementation only improves part of one.
No reliable generalization, model-size law, significance, remediation efficacy or
publication readiness follows from two reused authored cases.

Iteration 3 should prioritize the already pinned RootCauseBench external artifact:
license/provenance, visible-input versus oracle separation, all available grader
contracts, and a reusable native-replication adapter plan. Avoid another round of
fixture prompt tuning. Do not silently repair upstream scoring or call an adapted
metric canonical. Keep external inference gated on auditable input/scoring contracts.
The live action-interface check and original-control 12B v2 remain explicit pending
tasks, not completed experiments. Durable ledger: 2/25 complete; next wake proceeds
only if no active batch. Pause at 25 regardless of results.
