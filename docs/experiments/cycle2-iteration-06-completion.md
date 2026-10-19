# Cycle 2 iteration 6 completion

Run: `experiments/runs/cycle2-iteration06-prompt-v1`. Two smoke calls and four
diagnoses completed in approximately 85 seconds total; no retries or deadline failures.
Original and neutral wording each scored **1/2 origin accuracy** on the same frozen
packets, in balanced within-case order. All references pointed to existing evidence.
Tests: 24 runner/deadline/executable tests plus 59 snapshot/envelope tests passed.
Mock tests cover fail-stop, packet tampering and freeze-before-oracle-read.

Neutral wording improved the upstream-case explanation qualitatively, but did not
repair the downstream-case attribution. There it named producer in the structured
field while blaming the journey/driver in prose, misread `< 0`, and invented a driver
override absent from the actual code and execution output. This is a concrete
output-consistency and evidence-entailment failure, not missing evidence acquisition.
Removing the asymmetric wording alone was insufficient in this two-case control.
This does not establish that wording is irrelevant generally or that all models fail.

Keep neutral wording as the less leading baseline, without claiming accuracy gain.
Next: separately evaluate a compact claim-level output contract (observed quantity,
predicate outcome, requirement compliance per component, then origin) with independent
consistency scoring. Do not silently repair the origin using the oracle. Test source
and output order effects before blaming model capacity; model-size comparison remains
separate. Cases remain development data. No mitigation, external accuracy or human
time saving has been demonstrated. Old artifacts and negative results are unchanged.
