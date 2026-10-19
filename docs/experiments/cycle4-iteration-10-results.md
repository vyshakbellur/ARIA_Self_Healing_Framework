# Iteration 10: both baselines distinguish stored data from undeployed code

One development run per arm; identical frozen library/observation bytes, same model,
tools and bounds. No ARIA-specific method or executed repair was evaluated.

| Arm | Model requests | Tool calls | Estimated USD | API seconds | Cause/commit assessment |
|---|---:|---:|---:|---:|---|
| Ordinary | 5 | 12 | 0.108806 | 25.507 | Stored-price change; no culprit commit claimed |
| Checklist | 4 | 9 | 0.088232 | 21.210 | Stored-price change; no culprit commit claimed |

Both link changed snapshots to changed responses, distinguish the built mutant from
the observed baseline image, preserve uncertainty about the writer and authorized
business price, and propose verification before controlled correction. Neither says
a repair was executed. Both identify the multiply-by100 change as a separate risk,
not the cause of the captured data-state change.

The ordinary agent retrieved source showing direct data-to-response assignment and
runtime/build mapping, but never queried traces. It lists an observed catalog
instance without establishing request-level service binding. Do not score this as
a complete trace evidence chain. Its source_file field mixes a database location
with an alternative code location, so schema validity is not file-localization
accuracy. It does not claim to have identified the writer.

The checklist agent retrieved normal and affected trace projections and cited
/spans/14, /spans/62, /spans/72 and /runtime/0. The returned projections exactly
match the raw observation, and every cited pointer was delivered. This completes
the observed trace-to-image chain for the sampled requests, not continuous signed
deployment attestation. Its source_file and commit fields correctly remain empty
for the unidentified writer. The opening 'before/after' wording should be read as
sampled windows, not a precisely observed database-write time; its uncertainty
section explicitly states this limitation.

Offline citation-access audit: zero parsed citation ranges with unread lines,
zero unread structured pointers. This is access validation, not automatic semantic
grading. Manual review of both finals and tool sequences supports the assessments
above. Neither needed metrics to reach the diagnosis; this experiment establishes
no incremental benefit from multimodal telemetry. API seconds are not human time
saved. With one pair there is no significance, confidence interval or reliable
cost/speed superiority claim.

Artifacts: `cycle4-iteration10-{ordinary,checklist}-data-v1`,
`cycle4-iteration10-audit-v1` under `experiments/runs/`. All first responses and
tool trajectories preserved.25 focused tests passed before paid calls;26 including
citation regression passed afterward. Initial test-helper name `setup` collided
with pytest's legacy hook (3 setup errors); renamed before any paid call. No failed
model run was hidden or retried.

Pair estimate197038microUSD. Shared ledger now703047microUSD estimated actual,
130000unresolved reserve/cushion,4166953remaining of original$5. Pricing checked
against [official model documentation](https://developers.openai.com/api/docs/models/gpt-6-sol).
No local inference or VM usage. Tests, documentation and official API guidance
kept evidence contracts, comparison scope and cost limits explicit.

Decision: do not add orchestration on the basis of this case. Checklist guidance
improved observed evidence-chain completeness in this one run, but ordinary diagnosis
was already correct. Stop repeating price variants for paid success counts. Next
use the existing pinned external adapter/native grader on a preselected development
case or small set without reading evaluator truth into the agent. Inspect exposure
history before calling anything held out; keep canonical and adapted evaluation
labels distinct. A broader causal-applicability contribution remains unproven.
