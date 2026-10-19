# Cycle4 iteration25 — frozen matched synthesis and publication claim gate

## Result

Generated `experiments/runs/cycle4-iteration25-synthesis-v1/table.md` and
`summary.json` directly from frozen iteration23/24 predictions, scores and request
trajectories. Input manifest records hashes; prediction-freeze hashes are checked.
Prompt/schema/tool/recovery/budget contracts must match, incomplete case sets fail
closed, trajectory request counts and costs must agree with the delivery audits.
Three new unit tests check duplicate/missing pairs and abstention accounting.
Full regression:660 passed,1 skipped in23.82s.

| Endpoint | Ordinary | Checklist |
|---|---:|---:|
|Incident clusters|5|5|
|Exact culprit attribution|3/5|3/5|
|First-failing service|5/5|5/5|
|Abstention|2/5|2/5|
|Wrong code attribution|0/5|0/5|
|Incomplete report|0/5|0/5|
|Context-finalized|4/5|5/5|
|Model requests|25|23|
|Estimated API cost|$0.426949|$0.409331|

Paired exact-attribution outcomes: both correct2, ordinary-only1, checklist-only1,
neither correct1. The two arms do not solve precisely the same incidents. Selective
accuracy among attributed reports is3/3 for each, but hiding the40% abstention rate
would misrepresent diagnostic usefulness. None of these rates measures verified
repair or end-to-end resolution.

## Scientific interpretation

Question: is there an observed checklist advantage once identical contracts and
incident clusters are compared? No net attribution advantage appears in these five
cases. This is not proof of equivalence or absence of benefit elsewhere.
All48 requests share gpt-6-sol, low reasoning, default tier, store=false and2048
maximum output tokens. This controls inference settings, not stochastic variation;
there is one trajectory per arm/case, no within-family size comparison here.

The four abstaining trajectories missed the culprit diff. All four also hit the
context cutoff, as did five other trajectories. This supports retrieval/context
coverage as a candidate limitation, but cannot isolate it causally: evidence length,
selection behavior and prompt differences interact. A paid rerun on these exposed
cases would be development, not independent confirmation. No such rerun is made.

No significance claim is appropriate for this tiny, sequential, developer-exposed
sample. There are only two discordant pairs, evenly split. Do not create confidence
intervals by bootstrapping requests, tokens, spans or repeated arms as independent
incidents. A future confirmatory protocol must prespecify incident families,
sampling, primary endpoint, cluster-aware interval method and multiplicity control.
These requirements remain publication gaps rather than boxes checked by this pilot.

## Evidence quality remains a separate endpoint

Canonical correctness does not validate prose: both011 reports infer a trace link
across unequal literal trace IDs. Citation delivery also does not imply entailment;
ordinary015's contiguous citation bridges undelivered search gaps. The benchmark's
DynamoDB and adaptive-flush narratives need mechanistic validation before being
treated as executable repair specifications. Reports23/24 document those findings.
No post-hoc truth-based correction of predictions was made.

These matched cases all have canonical code culprits. They do not estimate false
commit blame on genuine non-code incidents; earlier non-code examples use different
contracts and must not be pooled into this table. Local code/data/config captures
are separate feasibility evidence, not extra independent external cases. The case010
retry and old schema variants are explicitly excluded.

## Publication gate and next decision

What is supported: a reproducible pilot, strong ordinary baselines, separation of
localization from attribution/abstention, and documented explanation/budget limits.
What is not supported: a novel ARIA method outperforming prior work, production
time savings, autonomous remediation, general accuracy estimates or ARR readiness.

Next: inspect available primary-source implementations for the nearest methods,
especially their retrieval budgets, evidence representation and verification, before
proposing any new policy. Then produce a scoped paper narrative using the generated
table and retain an explicit missing-evidence list. Final checkpoint28 must pause
the campaign even if the result remains negative. No additional API spend this
iteration; cumulative estimate$2.140835 plus$0.13 reservations remains unchanged.
