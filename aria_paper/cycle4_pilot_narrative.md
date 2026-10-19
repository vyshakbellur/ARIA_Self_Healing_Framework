# From Service Localization to Supported Change Attribution: An ARIA Pilot

Status: research working narrative, September30,2026. **Not submission-ready.**
This document does not replace or revive the superseded submission draft.

## Proposed abstract

Operational diagnosis requires more than identifying a failing service: a useful
assistant must connect symptoms to an applicable change, express uncertainty and
propose a checkable next action. We investigate this distinction using ARIA's
reproducible evidence and evaluation infrastructure. Local executions establish
separate code, stored-data and configuration failure mechanisms. A subsequent
external development study compares ordinary and checklist-guided agents with the
same model, evidence tools, reporting contract and resource limits across five
incident cases. Both agents correctly identify the first failing service in all five
cases, but each attributes the exact culprit in only three and abstains in two.
The discordant cases favor different agents. Nine of ten trajectories reach the
context cutoff; all four abstaining trajectories fail to retrieve the culprit diff.
Manual review also identifies explanation defects not captured by canonical answer
scores. These observations motivate evaluation that separates localization,
attribution, evidence support and coverage. They do not establish a novel diagnostic
method, population-level accuracy, verified remediation or human time savings.

## The narrative

The motivating workflow is credible: an engineer investigating an incident consults
telemetry, source, deployment history and configuration. Existing research already
addresses this workflow. The question cannot simply be whether an LLM can inspect
those sources. It is whether a specific intervention improves supported decisions
over capable existing agents under comparable information and resource constraints.

ARIA's current campaign first removed an evidence-navigation bottleneck for all
comparators. Ordinary and checklist agents then diagnosed the local positive
controls. We did not interpret those successes as evidence that orchestration was
necessary. External cases exposed reporting-contract defects, which were corrected
prospectively for both arms. A broader matched pilot then separated localization
success from incomplete causal attribution. This is an investigative progression,
not a sequence of independent confirmatory studies.

## Study and results

The comparable external subset is cases011–015 from the pinned RootCauseBench
artifact. Cases were developer-exposed and selected sequentially, not sampled to
support general prevalence estimates. Each arm ran once per case. The same
gpt-6-sol model, low reasoning setting, read/search tools, strict report schema,
ten-turn ceiling and context-based finalization rule were used. The checklist adds
generic applicability and counterevidence reminders; it is not a new ARIA algorithm.

Use the [generated result table](../experiments/runs/cycle4-iteration25-synthesis-v1/table.md)
and [machine-readable summary](../experiments/runs/cycle4-iteration25-synthesis-v1/summary.json).
Do not manually merge earlier contracts, local cases or the case010 retry into it.
The unit of comparison is the incident, not API calls or telemetry records.

Both arms have3/5 exact attributions,5/5 service localizations and2/5 abstentions.
There are two joint successes, one ordinary-only success, one checklist-only success
and one joint abstention. No incorrect commit is named in this subset, but all five
canonical causes are code changes; this does not measure false blame on non-code
incidents. Correct attribution among non-abstaining outputs must be reported with
its60% coverage, not presented alone as100% accuracy.

## Why the failures matter

The four abstaining runs missed the relevant diff. Context finalization is common,
including among successes, so it is a confound rather than a proven causal explanation.
An evidence-selection intervention deserves testing; it has not yet demonstrated
an advantage. More agents or larger models are not justified as conclusions here.

Conversely, a correct benchmark label can accompany unsupported reasoning. Both
agents accepted a parent-link interpretation across unequal literal trace IDs in
one case. Another answer cited a contiguous range spanning undelivered search gaps.
These are distinct problems: data identity, citation precision and causal entailment
must not be collapsed into one integrity score. Benchmark explanatory narratives
also require scrutiny before being treated as verified repair specifications.

## Position relative to prior work

[PRAXIS](https://arxiv.org/abs/2512.22113) already links observability to program
structure; its released source includes service/source routing and bounded code
exploration. [EviRCA](https://arxiv.org/abs/2609.19825) already separates deterministic
evidence extraction from reasoning. [RCAFlow](https://ojs.aaai.org/index.php/AAAI/article/view/36991)
and [OpsHarness](https://arxiv.org/abs/2608.25661) already address structured workflows
and harness adaptation. These are substantive overlaps, not just related citations.
Code inspection is documented in the [implementation audit](../docs/experiments/cycle4-iteration-26-results.md);
none was reproduced end to end in this campaign. No cross-paper accuracy ranking
is valid across different data, tasks, models and budgets.

## Claim-to-evidence map

| Claim | Evidence | Allowed wording |
|---|---|---|
|Local distinct causes can be captured|Reports03/08/16 and their artifacts|Feasibility on authored local scenarios|
|Localization and attribution differ|Frozen matched23/24 results|Observed separation in five exposed cases|
|Checklist improves accuracy|Equal3/5 totals, opposing wins|Not demonstrated|
|Evidence selection is a bottleneck|All four abstentions miss culprit diff|Candidate explanation, budget-confounded|
|Grounding is fully verified|Manual explanation/citation defects|Not demonstrated|
|Autonomous fixes work|No agent-executed repairs in matched study|Not evaluated|
|Engineers/customers save time|No human comparison or customer outcome|Motivation only|
|New framework is original|Substantial implementation overlap|Novelty remains unestablished|

## Submission blockers

1. Define an isolated contribution that survives comparison with prior methods;
   do not rename generic extraction, grounding or a checklist as novelty.
2. Reproduce eligible native baselines before adaptation, and document what changes.
3. Use independent fault families and a frozen confirmation set with code, config,
   data and external-dependency causes plus healthy and non-causal-change controls.
4. Prespecify primary endpoints, coverage/abstention, family-aware intervals and
   multiplicity handling. Five exposed cases cannot establish general superiority.
5. Test budget sensitivity and retrieval quality; control model settings and only
   claim model-size effects from appropriate within-family comparisons.
6. For actionable repair claims, execute bounded fixes in a disposable environment
   and independently verify recovery and regressions. For time savings, run an
   appropriately designed human/support workflow comparison.

## Recommended next research question—not a result

Does request-specific deployment/configuration applicability checking reduce false
change attribution at matched coverage and cost, beyond native evidence-extraction
and code-aware RCA baselines? Retain this question only if a fuller prior-art check
and stronger development cases establish a meaningful gap. Start with reuse of the
existing benchmark foundation and prior-work interfaces, not another full rewrite.
