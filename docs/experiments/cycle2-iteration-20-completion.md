# Iteration20 completion: reversible compaction does not resolve evidence-use failure

Run `experiments/runs/cycle2-iteration20-compact-diagnosis-v1`, six calls, no retry.
Two smoke successes, two extraction completions, one completed diagnosis, one
length-limited incomplete diagnosis. All raw calls retained and predictions frozen.
No VM, model inventory empty afterward.30 tests passed in0.22s including reversible
roundtrip and mocked runner success/first-smoke failure with no retry and frozen outputs.
Testing-strategy skill guided these implementation checks.

Packet55,369bytes vs66,359; all source files/observations/metadata retained by semantic
roundtrip. Extraction tokens29,983 full vs24,662 compact, elapsed60.54s vs49.73s.
Compact baseline24,673tokens/62.25s; structured24,738tokens/77.87s,768output tokens,
done_reason=length. Time differences are single-run descriptive observations, not
evidence of human time saved or a robust latency treatment effect.

Manual nonblinded extraction assessment: both return database_price10100 (actual
DB units101,nanos960000000) and response_price21 (control units, actual queried product
units10100,nanos960000000). Neither returns nanos. Source transformation is incorrectly
currency conversion or implicit int-to-float instead of conditional multiplication
of units by100 at units>=100. Both return catalog_language=en rather than Go; wording
could be made more explicit as programming language, so don't rely on that item alone.
The value-binding errors establish a problem before final causal attribution.

Compact baseline still says frontend, treats protocol choice as an alternative cause,
and recommends generic resilience measures. Structured raw fragment mentions catalog
but attributes the mechanism to frontend getProductPrice/currency conversion and
speculates about races. It is incomplete JSON, not a valid success and not repaired.
Operational diagnosis completion1/2; no correct completed diagnosis. Validity and
mechanism findings are separate from superficial mention of a service name.

Compaction alone insufficient on this development case. These results do not prove
which layer causes the failure: long-context attention, evidence presentation,
model capacity or provider/template behavior remain candidates. No new hypothesis
success, external result or publication-readiness gain claimed. Fixed order and
comparison with previous run limit causal interpretation. No original results changed.

Next: bounded diagnostic localization, not further cosmetic prompts: test small
single-resource extraction with explicit product/column bindings and a separately
queried whole source file, maintaining provenance and no oracle answers in prompts.
If small-input comprehension passes, prototype budgeted evidence retrieval; if not,
inspect provider/model behavior or use an installed alternative after its smoke gate.
Do not quietly drop failed/long-context cases.20/25 complete, five iterations remain.
