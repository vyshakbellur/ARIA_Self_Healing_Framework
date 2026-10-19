# Iteration 15/25 — live indexed acquisition

## Design and software checks

The [prospective protocol](attribution-iteration-15-protocol.md) evaluates the same
four development cases with a compact native-order all-service index and new
exact-change/pagination actions. V3 diagnosis semantics, model digest/options and
call/context ceilings are unchanged. New tool instructions/action schema and
initial packet are explicitly part of the acquisition treatment; this is not a
prompt-identical comparison. The exact request bodies contain the base system
text plus frozen INDEX_TOOLS suffix; the spec's system field is the base text.

Two scripted-loop tests verify index-to-change-to-answer flow, raw duplicate
preservation and the final-only diagnosis schema. Full suite: **404 passed,
1 skipped in 29.52 seconds**. The cross-service component is hash-checked against
the offline audited source. Dual-clock pre-send/completion safeguards are enabled.
Previous outputs and their timing deviations remain unchanged.

These tests establish API orchestration, not that a model chooses useful tools or
draws supported conclusions. An accessible change is not a retrieved diff, and a
nonempty metadata citation is not causal support. Testing-strategy guides this
separation; documentation preserves the limits of the acquisition comparison.

## Frozen results and audit closure

Run: `experiments/runs/rootcausebench-indexed-003-006-v1`. Generated table:
[verified analysis](../../experiments/runs/rootcausebench-indexed-003-006-analysis-v1/README.md).
All artifact hashes, request-body hashes and prediction-freeze hash verified.
All 12 raw responses validate against reconstructed per-call dynamic schemas;
actual system text includes the indexed-tool suffix. All message budgets and
dual-clock call/batch limits pass; batch elapsed approximately 120.41 seconds.
This is not a speed comparison with the earlier timing-deviating run.

Four valid diagnoses: **2/4 native culprit/no-code passes, 3/4 first-failing-service
hits**, versus 0/4 and 3/4 in iteration 12. Case003 still falsely blames a code
change for the operational bad-data incident. Case005 now returns an answer rather
than exhausting context, but its commit and service are wrong. Cases004/006 have
correct native commit selections, not demonstrated correct causal explanations.
No causal-origin labels or remedy-safety validation are available here.

Crucially, **4/4 selected the first entry in the initial deployment index**. Thus
the 2/4 score is identical to a post-hoc first-entry heuristic on this subset.
This is an observed association, not yet proof that position caused selection.
There were zero model-selected index-pagination or inspect_change calls: the
initial index was automatic. Eight model-selected searches occurred; none returned
a code diff. Case003's commit, log and metric searches were empty; its explanation
nevertheless claims logs show backlog. Case004's explanation discusses a database
bottleneck without establishing how its selected upstream commit caused it.
Case006 mainly repeats alert/timing evidence, not a code mechanism. A valid
reference to metadata is not evidence of causal support.

## Interpretation and next bounded experiment

The compact index resolves the observed context failure but does not establish
improved investigation. The unchanged local 4B model is still making unsupported
commit attributions; a broader efficacy run would currently confound position
selection with reasoning. This is a development result, not a blind holdout,
native Harbor replication, significance result or publication-readiness pass.

Next iteration: predeclare a reversal of only the displayed first index page on
these same four cases, preserving page membership, record identifiers, offsets,
model/settings and all other evidence. At most 24 calls; no retries or favorable
order selection. Compare selection changes and first-position agreement to this
frozen run; audit any wording/schema changes explicitly. This distinguishes a
position sensitivity from genuine acquisition before designing an evidence-use
intervention. Ten iterations remain after this closure; stop at 25 regardless of
whether results become positive. No additional inference was used to close this
interrupted iteration.
