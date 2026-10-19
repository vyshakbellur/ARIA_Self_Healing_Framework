# Iteration 11/25 — candidate presentation sensitivity

## Outcome

All four jobs completed in 16 calls (107.42-second call span; 1872 generated
tokens; maximum prompt count 2958). See the [generated paired table](../../experiments/runs/rootcausebench-candidate-order-analysis-v1/README.md)
and [input-equivalence checks](../../experiments/runs/rootcausebench-candidate-order-analysis-v1/pair-checks.json).
Case-001 selects the decoy in source order and the correct commit in reversed
order. Case-002 selects the correct commit in both arms, with byte-identical raw
message sequences and identical initial requests. First-failing service is correct
in every job. **Only one of two cases is correct across both tested orders.**

Do not report these as four independent incidents or select the better order.
All four raw citation lists contain duplicates, reported as warnings (1, 3, 4, 4)
without altering the lists. They cite only delivered nonempty IDs. Prediction,
artifact and exact request-body hashes verify; all record contents/source hashes
are unchanged between arms. Ledger: 11/25 complete.

Case-002 still claims logs confirm the story, although its literal multi-term log
search returns zero matches. The nonempty-ID restriction cannot prevent unsupported
claims in free text. Blast-radius Jaccard is 0 in every job, and native remediation
exact-string checks fail; no semantic safety or successful remedy is established.

## Design and acceptance policy

Four predeclared jobs compare source/reversed joined candidate order on two
development cases, with arm order counterbalanced across cases. See the
[protocol](attribution-iteration-11-protocol.md). Neutral selection metadata is
identical in both arms; only candidate array order changes. The one-candidate
case supplies an unchanged-input repeatability control, not another independent
incident. All four predictions are frozen before truth scoring.

V3 treats duplicate citation IDs as a warning and preserves the raw list. It still
rejects unknown/empty positive citations and inconsistent code/null decisions.
Acceptance gains relative to strict-v2 are policy changes, **not reasoning gains**.
Prior rejected outputs remain rejected in their original artifacts; no repairs or
selective retries were made. V1 remains the software default.

## Observed case-001 mechanism

The source-order answer selects the innocent handler commit listed first and
claims it changed lookup scope. The reversed-order answer selects the now-first
registration-removal commit, which is correct. Both had the same full diffs and
alert. The reversed explanation mentions bootstrap/lookup regression but does
not clearly establish the deletion-of-registration mechanism; its proposed
rollback is not a validated safe fix. The source-order explanation says logs
confirm its story despite no recovered log evidence.

This pair supports presentation sensitivity and is consistent with first-candidate
bias. It does not establish that every error is due to position or that reversing
all candidates is a general remedy. Selecting the favorable order after scoring
would be outcome-based selection; retain both arms and report robustness instead.

## Verification and limits

Five new tests cover unchanged raw duplicate IDs and warning counts, continued
empty/unknown-ID rejection, content-preserving reversal and one-entry invariance.
Full suite: **376 passed, 1 skipped in 23.11 seconds**. Testing-strategy separates
candidate content/order from validation behavior; documentation keeps the paired
design and limits explicit. Proposed remediation is never executed. First-failing
service remains separate from causal origin, which this native grader does not
independently label. These are exposed development cases, not confirmation.

## Next step

Stop tuning on these same two cases. Freeze this experimental policy and test a
small deterministic expansion on case-003 through case-006, with candidate order
preassigned by opaque case parity (odd source, even reversed) before prediction.
Use at most 24 calls total, retain all failures and stop the batch on transport
errors. Do not choose candidate order based on labels or use best-of-order scores.
The new cases are not used for prompt tuning, but prior benchmark/developer exposure
still precludes claiming a completely blind benchmark. Report code/no-code coverage
after the freeze; do not quietly replace cases to obtain a desired outcome.
Larger paired robustness evaluation and external efficacy remain outstanding.
