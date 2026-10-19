# Iteration 8/25 — adapted external diagnosis pilot

## Outcome

Twelve calls completed, all with normal stop reasons, in a 112.88-second call span.
One of two cases produced a semantically valid diagnosis; **0/2 native commit
passes and 1/2 valid-answer first-failing-service hits**. No output was repaired.
See the [artifact-generated table](../../experiments/runs/rootcausebench-adapted-pilot-analysis-v2/README.md).
Native scores and raw answers are retained separately. Ledger: 8/25 complete.

Case-001 blames an actual but innocent deployed commit (native decoy flag true),
gets first-failing service right, blast-radius Jaccard 0 and graded reward 0.
Case-002 returns cause_kind code with a null commit; the semantic validator rejects
it. It is a schema/semantic consistency failure, not a timeout or token truncation.
Its raw text remains available; a missing valid service score is counted as failure
in the two-case denominator, not asserted to be a demonstrated wrong localization.
Both selected cases have code-cause truth; no healthy/no-code performance was
tested. Native remediation equality compares a full prose answer to a categorical
label; this exact-string metric is not a semantic safety evaluation.

Artifact hashes, exact serialized request hashes, six-call ceilings and prediction
freeze hash all verify. Analysis v1 is retained; v2 corrects table wording from
'retrieved files' to 'files queried' because empty search results are not recovered
evidence, and distinguishes a missing valid answer from a no-code decision.

## Design

Two predeclared development cases, one installed 4B model, at most six inference
calls per case. See the [prospective protocol](attribution-iteration-08-protocol.md).
This uses native visible evidence and a bounded ARIA retrieval loop, not the
native Harbor shell agent. It is not an unseen holdout or a population accuracy
estimate. Sources, prompts, schema, options and input manifest hash are frozen.
Actual case truth is parsed only after both predictions are frozen.

Known no-code and uncertainty are distinct decisions: only explicit no_code maps
to native none. The native grader is reused unchanged. Native first-failing
service is not relabeled causal origin. Citation existence and a hash appearing
in delivered text do not establish causal support. Remedies are never executed.

## Failure analysis — case-001 evidence, before oracle scoring

The agent spends five retrieval requests on literal searches, including an alert
search that returns nothing, a commits search returning nothing, two matching
deployment snippets, one flag snippet and a logs search returning nothing. Quoted
multiword query strings are literal and can miss relevant data. The interface
returns that absence faithfully; the model does not recover with a broader query
or read within its remaining budget.

It then attributes the incident to one of the retrieved deployment hashes and
suggests rollback. That hash exists in visible evidence, but existence is not
causality. Its explanation says log analysis supports the failure, while the log
search returned zero matches. It cites E1 (alert) and E6 (empty logs search), not
the deployment/flag evidence supporting its temporal speculation. The flag was
changed at 09:37, while the displayed deployments are at 09:42; the claim that the
deployment introduced the flag is not supported by those snippets.

This isolates a substantive gap: narrow retrieval plus poor handling of negative
search results permits unsupported attribution even with schema-valid, existing
references. The pipeline should distinguish 'search executed' from 'supporting
evidence obtained'. Do not patch the scored answer after seeing labels.

## Software verification

Eight new tests cover explicit no-code/unknown translation, inconsistent cause
decisions, reference-versus-entailment distinction, request snapshots and context
budget enforcement. Full suite: **352 passed, 1 skipped in 33.29 seconds**.
The testing-strategy skill separates loop tests from actual diagnosis evaluation;
documentation preserves the limits of this small adapted pilot.

## Diagnostic checks and next experiment

Read-only source checks after prediction freeze show thread-title-determiner occurs
20 times in case-001 logs without surrounding double quotes; the quoted form has
zero occurrences. Neither that term nor ai-agent-svc appears in its commits file.
For case-002, gatewayservice appears 64 times in logs but zero times in commits.
Thus quoting contributes to some misses, but simply stripping quotes cannot solve
commit retrieval. The observed empty results do not establish absent evidence.
Commit files are 7584 and 11472 characters; blindly reading all within this small
call/context budget also needs an explicit allocation decision.

The debugging skill separated query failure from unavailable data and semantic
output inconsistency. Next iteration should make an acquisition-only change:
structured deployment-to-commit lookup, preserving full change context and explicit
missing-result metadata, with bounded byte accounting and no evaluator fields.
Hold the diagnosis contract/settings/cases fixed for the first comparison to avoid
confounding retrieval improvements with output repairs. Freeze the change and tests
before another at-most-12-call batch. A subsequent independent contract experiment
can address code-with-null inconsistency. No post-hoc answer correction.

These results do not yet test the ideal full-evidence hypothesis: the model did
not recover the relevant commit diffs. They do show that the current constrained
retrieval policy and reference-validity checks are insufficient. Scaling this
unchanged policy would measure a known acquisition bottleneck, not resolve it.
