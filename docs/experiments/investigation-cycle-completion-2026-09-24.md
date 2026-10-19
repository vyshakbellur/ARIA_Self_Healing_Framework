# Investigation cycle: completed, functional gate not passed

## Outcome

Ollama recovery allowed **32 completed inference calls**: 12 interface controls,
four schema-visible full-context replays, and 16 bounded-workflow calls. These
reuse **four authored development incidents**, not 32 independent cases. The
workflow is not ready for a confirmation-scale run or publication efficacy claim.
The container VM remained stopped; no remediation was executed.

Both Gemma 3 4B and 12B passed six given-answer controls (checkout, pricing and
null, with/without visible schema). The 4B full-context replay with explicit schema
still returned checkout in all four cases: 0/4 correct originating services. This
does not establish that decoding is correct in every context, but does not support
schema visibility as the sufficient explanation of the earlier 0/8 failure.

The generated, trajectory-audited table is at
`experiments/runs/investigation-iteration-summary-2026-09-24-v2/README.md`.

| Development treatment | Accepted diagnoses | Correct origin | Tool requests |
|---|---:|---:|---:|
| Gemma 4B, JSON mode | 0/4 | 0/4 | 0 |
| Gemma 4B, typed decoding | 2/4 | 0/4 | 0 |
| Gemma 4B, typed decoding + evidence-first instructions/task | 1/4 | 0/4 | 0 |
| Gemma 12B, same evidence-first protocol | 4/4 | 0/4 | 0 |

Accepted means reference/consistency checks passed, not correct, safe or useful.
All workflow variants miss the one causal commit. Correct null commit answers on
the other controls must not be presented as causal-commit detection success.
The 4B-v3 and 12B messages and inference options were compared directly and match.
This small, sequential, adaptively developed comparison is not a model-size study
with inferential power. No confidence intervals or significance tests are justified
by treating these repeated observations as independent incidents.

## Failure diagnosis

1. **Formatting:** unconstrained generation returns arrays in required text fields.
   Typed decoding removed this failure mode in the inspected run; it did not
   repair evidence use or origin accuracy.
2. **Premature stopping:** every workflow call returned a final diagnosis before
   using a tool. Relevant logs, traces, code and deployment data were available
   behind tools, but never retrieved. Instructions alone did not correct this.
3. **Evidence misreading:** 12B calls pricing healthy in the outage cases although
   the supplied incident counters contain one pricing error in every cohort.
   In the code-regression case, the visible error location is mistaken for origin.
4. **Unsupported action advice:** 12B suggests checkout rollback in the no-deployment
   case and a default quote in the innocent-change/outage case. The latter admits
   pricing inaccuracies yet presents continued order processing as a mitigation.
   No suggested action was executed. These require semantic/business validation,
   not merely valid citations or JSON.
5. **Healthy-case/task ambiguity:** 12B invents a latency incident in the healthy
   control. Each cohort has only one request per phase; durations are descriptive
   instrumentation readings, not a performance study. The packet lacks a calibrated
   latency SLO. Before external evaluation, explicitly define functional failure
   versus performance failure and collect enough requests for the latter. Do not
   hide this limitation or infer general model incapability from these fixtures.

The evidence-first variant repairs omission of packet task text and makes the
intended evidence-use policy explicit. It is opt-in so the earlier protocol can
still be reconstructed. It is an experimental implementation, not an effective
fix established by these results.

## Implementation and verification

- Added typed request/diagnosis decoding, model-specific control gating and optional
  task/evidence-use instructions. Budget stays four checks plus final opportunity;
  neither workflow used its available checks.
- Saved evaluator truth separately from model inputs, source/input fingerprints,
  controls, exact messages, raw responses, result hashes and per-call timing/tokens.
- Added trajectory reconstruction without invoking a model; hash checks and exact
  message/result checks underpin generated tables. Rejected outputs can have
  different first-invalid-field messages because validation iterates a Python set;
  rejection type is compared in that case. Transport failures without responses
  fail audit rather than being silently reconstructed.
- Snapshot integrity and semantic replay are not signed attestations or proof of
  stable model weights throughout execution. Inventory digests are recorded;
  before/after provider identity validation remains a confirmation prerequisite.
- Full suite: **263 passed, 1 skipped** (67.46 seconds). Latest model-gate tests
  are included. Schema tests use the installed optional `jsonschema` validator.
  `git diff --check` passes for tracked changes. All old runs remain unchanged.

## Next bounded experiment

Do not add more free-form prompt variants to these four cases. Implement a
deterministic evidence-acquisition baseline, then compare it with model-selected
retrieval using the SAME evidence vocabulary and explicit total token/call budget.
Separate whether the required evidence was acquired from whether the final model
interpreted it correctly. Add fine-grained observation references and claim checks;
record unsupported action recommendations as failures even when no commit is named.
Freeze the revised functional/performance task contract before further outcomes.

Only after the functional gate passes should we move to the existing container
benchmark, verify image/source provenance and build a held-out external comparison.
Do not enlarge the case count merely to make an unreliable loop look substantial.

## Publication boundary

[The updated gates and prior-art audit](publication-gates-2026-09-24.md) record
direct overlap with EviRCA, APSys code/document retrieval work, AIOpsLab and the
newly identified RootCauseBench. The latter already includes commit attribution
and innocent-deployment/no-code-cause controls. Its pinned tree and one grader were
inspected; no native benchmark run or accuracy reproduction was performed.

The prospective contribution must be demonstrated beyond those capabilities.
The old frozen RCAEval/context-sensitivity study remains separate and unchanged.
No publication readiness, autonomous remediation, superiority or human time-saving
claim follows from this cycle.
