# Iteration 1/20 — decoder consistency isolated

## Outcome

Completed eight new Gemma3:4b calls, no retries. Original four development cases,
both acquisition policies. Model digest, packets, initial messages, options,
ceilings and scoring match the preserved v1 baseline; only decoder schema changed.
Audits reconstruct every request and result. The complete software suite reports
**301 passed, 1 skipped** (98.56 seconds); five older acquisition runs still audit.

[Generated before/after table](../../experiments/runs/attribution-iteration-01-analysis-v1/README.md)
and its provenance bind both immutable runs. Candidate artifacts are at
`experiments/runs/attribution-contract-v2-gemma4b-original-v1`.

V2 constrains healthy output consistency, evidence citations and exact commit
references to delivered evidence; it never selects a status, origin or causal
commit using evaluator labels. Prompts and acquisition logic are unchanged.
Null remains available. Unknown cannot blame a commit. Explicit runtime schema
validation rejects provider noncompliance. The v1 decoder remains the default;
v2 is an experimental opt-in, not a production-approved diagnosis system.

All eight v2 responses pass reference/consistency validation, versus three of
eight v1 responses. Deterministic end-to-end origin correctness is 2/4, with one
causal-commit hit; model-selected is 1/4, with no causal-commit hit. Both healthy
controls now satisfy the output contract. Neither policy requested model tools.

**Do not interpret this as a demonstrated reasoning improvement.** The old raw
pricing answer already named pricing but had an unsupported commit reference;
the old healthy answer already said healthy but listed failures. Grammar changes
converted some invalid outputs to admissible ones. All rejected old outputs stay
rejected; old scores were not edited. This is development evidence, not significance.

## Why the design-board expectation does not yet hold

1. **Interface defect, directly supported:** v1 permitted internally inconsistent
   healthy answers and arbitrary hashes. Versioned grammar removes these invalid
   choices without looking at truth. Unit tests caught and fixed an initial shared
   schema-object aliasing mistake before inference; explanation text is not
   accidentally constrained to evidence IDs. jsonschema is now a declared runtime
   dependency (installed evaluation version 4.23.0).
2. **Acquisition behavior, observed:** model-selected conditions repeatedly
   finalize without any tool requests. Evidence existing in storage is not the
   same as evidence reaching the diagnosis model. Do not call these successful
   autonomous investigations.
3. **Causal reasoning, still failing:** the no-deployment outage is attributed to
   checkout despite pricing errors and dependency evidence. Reference-valid output
   does not establish directionality or entailment. Correct answers can still
   misdescribe affected cohorts and business behavior.
4. **Confounding by recent changes, exposed more clearly:** the innocent checkout
   commit is now a legal candidate, and the deterministic response selects it.
   It explicitly says recent does not necessarily mean causal while still blaming
   that change. One of three no-code controls has raw false commit blame under
   v2, versus two under v1. Importantly, v2's false blame is accepted, whereas the
   prior invalid references were rejected. Increased validity can make a wrong
   diagnosis more convincing; a safety regression must not be hidden by headline
   accuracy or acceptance.
5. **Evidence sufficiency is a hypothesis, not a guarantee:** architecture, recent
   changes and telemetry can make a problem identifiable, but the model must
   acquire, interpret and connect them correctly. The current results do not
   refute the broad usefulness of multifaceted evidence. They do reject treating
   evidence availability or a parsed JSON answer as proof of causal investigation.

## Next bounded iterations

Iteration 2: apply this SAME frozen v2 decoder to the matched directional pair,
then same-family 12B controls within the 24-call ceiling. Do not change prompts
while attributing differences to the decoder. Keep decoder validity, raw origin,
strict origin, exact commit and innocent-change blame separate.

Subsequent work: isolate acquisition coverage from causal-evidence interpretation;
introduce explicit supporting/contradicting evidence and verified reference spans
without pretending reference existence proves entailment. Evaluate abstention,
innocent-change and silent-business-error controls. Avoid default-price fixes.

Proceed with the pinned external grader/adapter audit and native replication
prerequisites in early subsequent iterations; do not spend all 20 cycles optimizing
the authored fixtures. Freeze external inputs/splits/scoring before inference.
No promise that 20 iterations will establish a publishable advantage.

## Scheduling and stop

The former ARIA novelty heartbeat now runs this bounded research cycle every
20 minutes in the existing task. The durable ledger outside the repository records
iteration 1 complete and limits the cycle to 20 substantive iterations. It must
pause at the limit, never overlap active batches, and preserve negative results.
Repository access was granted only for this interactive turn. A scheduled wake
without persistent write/network permissions must pause and request access once,
not evade the sandbox. Local scheduling requires the computer/app to be available.
