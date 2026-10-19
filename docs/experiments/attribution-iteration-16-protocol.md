# Iteration 16/25 — first index page order diagnostic

## Hypothesis and intervention

Iteration15 chose the first index entry in all four development cases. Test
whether reversing only that displayed page changes attribution toward its new
first entry. Same cases003–006, same Gemma3:4b digest/options, v3 schema, system
text and acquisition tools. Preserve page membership, record_index, next_offset,
all other metadata and later tool responses. The initial raw tool response/audit
remain source order; the delivered packet records the presentation permutation.
Do not reorder the underlying data or other pages. Compare with frozen iteration15,
not a contemporaneously rerun arm; temporal nondeterminism remains a limitation.

## Tests and endpoints

Before calls: scripted-loop test must show reversing the displayed entries restores
the original initial messages exactly, without mutating raw action responses;
the final-only schema stays unchanged. Confirm the first request in each live
case matches its iteration15 counterpart after undoing only the page reversal.
Verify model/options/schema/system, source provenance, predictions frozen before
oracle parsing, per-call dynamic schemas and budgets.

Primary diagnostic endpoints: changed culprit decisions across orders, selections
matching displayed first position, and stability of correct attribution on both
orders. Count incidents, not calls or arms, as independent units. Position-following
selection supports order sensitivity on these cases, not a universal model claim.
Unchanged selection does not prove mechanism understanding. Report actual code-diff
retrieval, code blame on no-code truth, service accuracy, unsupported explanation
claims and unvalidated remedy safety separately. No significance test on four
development cases; no novelty or publication-readiness claim.

## Bounds and stopping

One reversed arm, four cases, at most six calls each/24 total; no retries or case
replacement. Same 12000 serialized message-byte cap, 900 generated tokens/call,
60-second call and 720-second batch dual-clock guards. Retain failures/late raw
outputs and halt subsequent calls after time failure. Preserve all prior artifacts.
After this diagnostic, use the result to design one evidence-use intervention,
then freeze for broader unused-case evaluation rather than tuning these cases
until positive. Hard overall stop remains25 iterations.
