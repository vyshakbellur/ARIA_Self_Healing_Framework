# Iteration24: ordinary agent and checklist both find the authored defect

Raw trajectories and results: `experiments/runs/cycle3-iteration24-{ordinary,checklist}-pilot-v2`.
Artifact-derived access/accounting audit: `cycle3-iteration24-pilot-audit-v1/audit.json`.

| Observation | Ordinary | Checklist |
|---|---:|---:|
| Completed model calls | 6 | 5 |
| Retrieval calls | 15 | 12 |
| Sum of API-call seconds | 24.819 | 22.118 |
| Conservative usage estimate, USD | 0.107277 | 0.084614 |
| Maximum serialized request bytes | 36507 | 36459 |
| Parsed citation groups / groups with unread lines | 18 / 0 | 10 / 0 |
| Final report produced | yes | yes |

Library bytes are identical. Both runs used the same model, tools, caps and finalization
policy, but selected different documents. Numbers are descriptive, not inferential.
API seconds are not human investigation time or customer time saved. Citation access
checks do not establish that each cited line entails its claim.

## Semantic review

Both reports correctly identify `parseProductRow` in `src/product-catalog/main.go`,
commit `483280ca614433d6b107d25d05c9c99662e3dd04`, and the conditional multiplication
of units by100 while nanos remain unchanged. This explains101.96 versus10100.96,
not an exact100-fold multiplication of the complete decimal price.
Both read the Git modification, source and actual database/response evidence.

Both map the suspect revision to its observed image/container, and neither falsely
claims to have verified the individual request-to-serving-instance join. Their
trace searches returned matching trace-ID lines but not surrounding resource
identity. Both were forced to finalize by the byte-headroom policy at the next turn.
Thus the detailed join is incomplete, not absent from the underlying capture.

The ordinary report notes that before/after database prices argue against a
persistent database change; the checklist report explicitly retains transient and
unobserved alternatives. Endpoint snapshots cannot rule out intervening changes.
Ordinary performs two fruitless searches for17500, a price appearing elsewhere in
the catalog database but not in sampled responses; this is navigational overhead,
not hallucinated final evidence. Checklist reads only the first60 flag lines; it
does not claim complete flag exclusion. Neither reads metric records substantively.

Both propose fixing/reverting the conversion and validating resulting prices.
Checklist includes tests around the100-unit boundary and warns against compensating
by altering database prices. Ordinary suggests withdrawing the suspect image.
These are sensible proposals for this laboratory, not executed or verified repairs.

## Decision

Ordinary baseline is already capable on this easy scoped case; checklist advantage
is NOT established by a one-run difference in calls/cost. No ARIA intervention was
tested in this pair, so there is no ARIA uplift result. The repair to the harness
enabled final answers; it did not establish a reasoning-method contribution.

Retrieval ergonomics and budget termination plausibly limit complete trace binding.
Test structured trace/resource queries equally available to every arm before
attributing that incompleteness to model reasoning. No further tuning this cycle:
iteration25 synthesizes and pauses at the authorized cap.
