# Iteration 16/25 — initial index order diagnostic

## Intervention and verification

The [prospective protocol](attribution-iteration-16-protocol.md) fixes four
development cases and reverses only the displayed initial deployment index page.
Raw tool actions and session audit remain in native order; delivered evidence
records the reversed presentation. Entries retain record identifiers, membership,
pagination metadata and hashes. The implementation does not rank by truth or
change subsequent lookup responses, tool descriptions or decoder schema.

Two added tests verify exact initial-packet equivalence after undoing reversal,
unchanged raw audit/action records and rejection of reversal without indexed
acquisition. First test attempt failed because the fixture's parent directory
was missing; repaired fixture setup before inference. Targeted suite: 4 passed.
Full suite: **406 passed, 1 skipped in 27.88 seconds**. Testing-strategy separates
orchestration checks from diagnosis efficacy; documentation records the protocol
and all limitations without upgrading a commit match into causal understanding.

Run: `experiments/runs/rootcausebench-index-order-003-006-v1`.
Comparator: `experiments/runs/rootcausebench-indexed-003-006-v1` (iteration15).
The comparator was not rerun: sequential-arm temporal nondeterminism remains a
limitation even with fixed digest, temperature and seed.

## Results

Generated [paired table](../../experiments/runs/rootcausebench-index-order-003-006-analysis-v2/README.md)
and [per-case table](../../experiments/runs/rootcausebench-index-order-003-006-table-v1/README.md)
are derived from verified frozen artifacts, not hand-entered scores. Analysisv1
is preserved; v2 distinguishes a changed valid diagnosis from a missing answer
(case005), rather than treating context exhaustion as a new culprit decision.

- Native culprit/no-code passes: source **2/4**, reversed **0/4**.
- First-failing service: reversed **3/4**; all three completed answers locate it.
- Valid diagnoses: source4/4, reversed3/4. Case005 exhausts context after five
  requests; no retry and no replacement case.
- All three paired valid answers change commit. Cases003/006 follow the new
  first entry; case004 selects a different entry, so this is not a universal
  always-pick-first rule. Correct in both orders: **0/4 incidents**.
- Zero inspect_change calls in either arm. Reversed case005 does search commits,
  but an attempted search is not proof of obtaining the discriminating diff.
- Case003 still falsely attributes the no-code incident to an innocent commit,
  now recommending rollback. Case004 also selects a labeled decoy. Case006's
  wrong selection is not marked as the native benchmark's designated decoy.
- Cases003/006 claim log observations without delivered supporting log results;
  case004 restates the database alert without establishing a commit mechanism.
  Citation validity does not establish explanation support. Remedies were neither
  executed nor validated; causal-origin accuracy remains unlabelled here.

Fifteen model calls, approximately139.16 seconds within the720-second batch bound.
Every raw response validates against its reconstructed dynamic schema. All sent
message budgets and wall/monotonic call/batch bounds pass. All four first request
bodies match the source run **exactly** after undoing only the displayed page
reversal, including model/options, system instructions, schema and other evidence.
All request/artifact hashes and prediction-freeze hash pass verification.

## Interpretation and next step

The apparent iteration15 accuracy gain is not robust to presentation order.
There is direct paired evidence of order sensitivity on these development cases,
but the sequential design does not exclude runtime nondeterminism, and n=4 does
not justify a population claim. The result does not disprove the value of combined
telemetry/code evidence: the model largely failed to acquire that evidence.

Next: one preregistered controlled evidence-use diagnostic, separating agent
retrieval from an answer-independent explicitly supplied evidence packet. Use
paired code-caused versus bad-data/innocent-change synthetic controls with known
mechanisms and decoys, fixed budgets and no oracle-driven candidate selection.
Score discriminating-evidence acquisition, attribution, unsupported blame and
explanation support separately. This is a mechanism control, not external efficacy.
Then freeze a justified intervention for unused-case replication rather than
spending the remaining nine iterations tuning these four cases. Publication
readiness remains blocked on robust evidence-supported diagnosis.
