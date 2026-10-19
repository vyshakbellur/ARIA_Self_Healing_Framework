# Iteration 9/25 — full deployed diffs help one case, not explanation grounding

## Outcome

The acquisition-only change yields **1/2 native commit passes versus 0/2** in the
preserved literal-search pilot. Both cases now have valid answers and correct
native first-failing services (2/2 versus 1/2 valid-answer hits). Seven calls were
consumed versus twelve, but total call span was 123.58 seconds versus 112.88:
**fewer calls did not produce lower wall time**. Output tokens: 868; maximum
observed prompt count: 2724. This is a two-case development comparison, not a
statistically supported gain or a claim of publication-level efficacy.

See the [generated result table](../../experiments/runs/rootcausebench-adapted-pilot-analysis-v3/README.md)
and [prospective protocol](attribution-iteration-09-protocol.md).
All original results remain intact. Ledger: 9/25 complete.

## What changed and what did not

A deterministic initial packet joins the alert service's visible deployment
records to exact full hashes in the visible commit list. It preserves whole commit
objects/diffs, source ordering and decoys, with explicit missing-record flags and
three source hashes. Case-001 receives two entries (2483 serialized bytes);
case-002 receives one (1537 bytes). Both fit the declared 8000-byte bundle cap.
The result was independently reconstructed and matched to the saved evidence.

Model digest, settings, system prompt, diagnosis/action schema, cases, input
manifest and inference/context ceilings match v1. Only acquisition changes; extra
initial evidence and an extra host operation are part of that treatment. This is
not matched consumed input, evidence or operation count. The six-call ceiling
remains, and both agents can still search/read the original files.

Nine new tests check exact joins, preservation of multiple deployments, explicit
missing commits, duplicate/invalid inputs, overflow and response-byte accounting.
Full suite: **361 passed, 1 skipped in 37.26 seconds**. Prediction freeze, exact
serialized request hashes and prior-run artifact hashes verify. The testing skill
guided boundary tests; documentation separates the acquisition effect from outcome
validity and semantic support. No oracle labels inform the join.

## Remaining failures

**Case-001:** despite receiving both full diffs, the model still blames the innocent
lookup-handler change rather than the registration-removal change. It makes one
additional search (empty result) and stops after two calls. Its scope explanation
follows the superficial endpoint match, not the causal effect of removing registry
initialization. It cites the alert and empty search, not the joined changes. This
shows that providing the missing diffs alone is insufficient in this case. A
candidate-order or early-stopping explanation is possible, not yet established.

**Case-002:** now selects the correct JWT expiry-validation commit and describes
removed clock-skew leeway, consistent with the delivered diff. But it cites E5
metrics and E6 traces as confirming observations even though both searches return
zero matches. Its log and extra alert searches are also empty. The correct code
evidence is E2, which it does not cite. Thus native graded reward 1 is **not proof
of a faithful explanation**. Blast-radius Jaccard remains 0 in both cases, and
native remediation exact-label equality remains false. Suggested remedies were
not executed or independently safety-validated.

## Next bounded experiment

Hold this acquisition policy and model/settings fixed. Test an output-contract-only
repair: make code/no_code/unknown combinations structurally consistent and allow
citations only to delivered nonempty evidence, distinguishing no search match from
support. Preserve the raw negative search results for reasoning. Validate guards
offline, freeze a new two-case development comparison, and retain all failed or
abstaining outputs; do not repair either frozen answer. Citation validity still
cannot prove causal entailment, so manual claim-to-evidence assessment remains
separate. A later candidate-order control should test the remaining decoy failure
without changing evidence content. Broader external validation remains necessary.
