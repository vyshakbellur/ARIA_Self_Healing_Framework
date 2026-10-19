# Iteration8: additional prior-art overlap and evidence-admission gap

New primary source inspected: Beyond Fault Localization, arXiv2608.21310v1,
https://arxiv.org/html/2608.21310v1, especially sectionsV-C andVI.
DiagGuard places a Grounder and Verifier around a diagnostic agent; its taxonomy
already includes missing baseline/timing/granularity checks and unsupported claims.
Therefore generic evidence-grounding plus verification is not an ARIA contribution.
The paper reports localization gains on another benchmark/model, but those results
are author-reported, not reproduced here. Do not claim our policy is distinct just
because it uses different terminology. The inspected text does not establish a
paired revision/request-cohort repair evaluation; that is only a candidate gap.
Code/prompts release is promised in the paper; canonical artifact availability
and reproducibility remain to be checked before any canonical baseline claim.

Local code audit: collect_deployed_changes records whole-repository deployment
diffs and explicitly disclaims causality/authentication. price_snapshot.observation_packet
uses cohort=unknown and retains selected span fields but not resource instance/version
attributes. Its deployment image is phase-wide. Thus existing frozen packets cannot
establish which revision served an individual failing request during a mixed rollout.
The synthetic replay has region/client cohorts but is not independent evidence of
real mixed-version service execution. Do not silently upgrade frozen artifacts.
Colima aria-benchmark remains stopped,3CPU/5GiB; no runtime changes this iteration.

Decision: no-go for scaling current packets into a mixed-version efficacy claim.
Next is a separate capture-feasibility gate: preserve observed resource identity,
bind each trace to a runtime instance/image and recorded source build, distinguish
missing/ambiguous identity from exclusion, and validate positive/negative cases.
Only after live joins and independent business invariants pass may the paired
pilot proceed. Include ordinary agent, simple checklist and a clearly labeled
DiagGuard-inspired comparator if canonical prompts are unavailable; do not call
an adaptation a reproduction. Same accessible evidence and aggregate budget.
Reject extra complexity if ordinary agent/checklist already solves the cases.
Zero model calls and no empirical novelty or performance claim this iteration.
