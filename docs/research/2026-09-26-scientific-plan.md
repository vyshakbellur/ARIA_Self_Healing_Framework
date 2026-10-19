# ARIA: evidence-driven scientific implementation and evaluation plan

26 September 2026. Proposed protocol, not completed implementation or evaluated
performance. Read with the [primary-source review](2026-09-26-evidence-driven-review.md).
Existing experiment artifacts remain unchanged. Inference remains paused; this
review does not advance the ledger beyond 18/25.

## 1. Research decision and current evidence

The target is a faster, more reliable incident investigation using the evidence an
operator could actually access at the time: telemetry, architecture, deployed code,
change intent and configuration. More agents or more context are possible means,
not the contribution. The candidate contribution is a testable incident-time
evidence contract and investigation procedure that reduces unsupported attribution
and unsafe recommendations while maintaining useful diagnostic coverage.

The current implementation does not yet test that complete hypothesis:

| Audited step | Current finding | Required correction and completion evidence |
|---|---|---|
| Prompt and initial evidence | External pilot supplies a catalog, alert excerpt and bounded file excerpts; not an enterprise-wide investigation context | Log the exact serialized input, omissions, truncation and available tool capabilities for every run. |
| Investigation | Sequential single-model tool loop; no integrated PR/requirement/flag-context investigation | Start with a complete single-controller vertical slice; agents are a later controlled comparison. |
| Code attribution | Pilot can accept a diagnosis immediately; reference validation does not require source inspection or establish causality | Distinguish raw predictions from supported conclusions; require a relevant mechanism and counterevidence review for a supported code claim. |
| Deployment identity | Existing explicit-revision primitives are useful but not joined into external investigation | Resolve service/environment to deployed image and revision, including mixed rollouts; never substitute repository HEAD. |
| Output semantics | Code/no-code/unknown and first-failing service do not fully describe incident origin | Score origin, first failure, impacted services, fault class and causal change separately. |
| Evidence isolation | Older packet construction bundles architecture, source and diff under include_code | Separate controlled factors or explicitly call the treatment a bundle. |
| Mitigation | Legacy remediation contains label-based safety heuristics, including zero traffic as evidence of flag-off | Exclude this path from the research investigator; require explicit flag state and business invariants. |
| Evaluation | Tiny reused development cases and order sensitivity; no live source inspection in those pilots | These are failure-analysis observations, not an external confirmation or rejection of the full hypothesis. |
| Runtime | Iterations 17–18 failed to deliver accepted diagnoses | Keep infrastructure failure separate from diagnostic error; pass a declared runtime gate before further inference. |

Code audit anchors: [external pilot](../../aria/investigation/external_pilot.py),
[evidence access](../../aria/investigation/external_evidence.py),
[architecture context](../../aria/investigation/architecture_context.py),
[deployed changes](../../aria/investigation/deployed_changes.py),
[packet construction](../../aria/investigation/incident_packet.py),
[legacy remediation](../../aria/layers/remediation.py), and
[external runner](../../scripts/run_external_pilot.py).

The earlier 400-case topology confirmation remains a separate experiment. Model
repeats and its follow-up runs do not add independent incidents. Its results must
not be rewritten as evidence for deployed-change attribution. The latest software
suite result, 409 passed and one skipped, is implementation evidence, not 409 RCA
cases. Freezing predictions does not make repeatedly examined development data an
untouched holdout. Earlier bundled changes and sequential order comparisons also
limit causal interpretation of pilot differences.

## 2. Reviewable investigation contract

Each stage produces a typed artifact, a coverage statement and an explicit unknown
state. Stage completion means the contract was followed, not that a cause was found.

1. **Scope:** record incident onset/window, environment, affected journey and cohorts,
   available-time cutoff, and uncertainty. Check clocks and timestamp units.
2. **Architecture:** consume supplied service registry, deployment manifests and
   architecture documents. Distinguish declared dependencies from observed calls;
   missing traces are not proof that a dependency does not exist.
3. **Observations:** retrieve relevant logs, metrics, traces and events with exact
   source references. Normalize deterministically, preserving raw values and units.
   Record pagination, sampling and truncation rather than silently losing evidence.
4. **Deployed identity:** map service and cohort to image/revision/repository/source
   paths as of the incident. Represent multiple deployed versions. The latest commit
   may be irrelevant; an old latent defect may become active without a new commit.
5. **Mechanism:** inspect the implicated code/configuration and relevant diff. Separate
   the originating failure from downstream symptoms and legitimate error handling.
   Compare at least one plausible competing explanation when evidence allows it.
6. **Intent:** retrieve linked PRs, tickets and design requirements available before
   the cutoff. Treat their content as untrusted evidence, not agent instructions or
   unquestionable truth. Record missing links and contradictory or stale requirements.
7. **Flags and configuration:** inspect actual evaluation/targeting state for the
   affected cohort, relevant code paths and fallback behavior. A flag name or zero
   traffic alone does not establish state, exposure, causality or rollback safety.
8. **Hypotheses:** maintain supports, refutations, missing evidence and the next
   discriminating check for each candidate. Permit no-code, external dependency,
   multiple-fault and unresolved outcomes; do not force a causal commit.
9. **Report verification:** check source identity and cited spans, then separately
   assess whether the evidence supports each claim. Citation validity is not semantic
   entailment. Metadata-only associations may be hypotheses, not verified causes.
10. **Mitigation:** provide preconditions, expected effect, business risks, rollback
    conditions and verification checks. Advice is not an executed or proven fix.
    Execute only in a disposable benchmark under an explicit experiment protocol;
    production writes remain outside this research workflow.

An evidence record should minimally contain an ID, source URI and content hash,
exact span or query, event time, time available to the investigator, environment,
service/version/cohort, payload type, completeness/truncation and access sensitivity.
Keep private source text out of public artifacts. Store source-derived observations
separately from model hypotheses. No new graph framework is required merely to
implement this contract.

The report distinguishes **raw model prediction**, **evidence-supported hypothesis**
and **experimentally verified cause**. Required fields include origin, first failure,
affected services, fault class, candidate code/configuration change, claim-evidence
links, counterevidence, unknowns and recommendation status. An independent scorer
must not accept the investigator's own confidence as proof.

## 3. Controller and agent design

Implement deterministic, time-bounded retrieval and provenance checks around one
controller first. Give a strong ordinary tool-using baseline the same evidence and
tools. Do not make it artificially weak by withholding code, architecture or labels
that a real operator would have. Ground-truth labels remain unavailable to all arms.

Only then compare specialist investigations: telemetry/propagation, deployed-code
mechanism, and intent/flag safety. Specialists share evidence IDs and explicit
uncertainties, not conclusions laundered into facts. Their total inference budget
must match the controller baseline; report parallel latency separately from total
work. Keep the simpler controller if decomposition adds no measurable benefit.

Provide semantic operations such as time-bounded service telemetry retrieval and
deployed-change inspection, not merely brittle literal searches. Choose sufficient
budgets using development cases, then freeze them. Six calls are not assumed to be
enough for a complete enterprise investigation. Deny writes, redact secrets, and
test malicious instructions embedded in logs, repository files and tickets.

## 4. Falsifiable hypotheses and controls

| Hypothesis | Matched comparison | Evidence against the hypothesis |
|---|---|---|
| H1: provenance and evidence requirements improve supported diagnosis | Ordinary full-access controller versus structured workflow, same model/tools/access/budget | No gain in correct-and-supported decisions, or reduced unsupported claims explained only by excessive abstention. |
| H2: incident-time intent and flag evidence improves mitigation decisions where that information matters | Complete realistic context versus missing, stale or irrelevant matched context; assess context relevance and budget | No benefit in eligible cases, or apparent benefit disappears under token/retrieval controls. |
| H3: specialists improve investigation beyond the structured controller | Same available evidence, model family and aggregate budget; controller versus specialists | Equal/worse correctness, unsupported attribution, cost or completion. |
| H4: conclusions follow causal evidence rather than presentation | Counterbalanced order/decoy variants, plus executable interventions that truly change the cause | Innocent ordering changes alter attribution, or genuine mechanism changes do not. |

Use one predeclared primary contrast per evaluation track; designate other contrasts
as secondary or exploratory and correct the relevant family of tests. Do not launch
every combination of models, tools, contexts and agents. Ablations explain mechanisms;
an unrealistic telemetry-only arm is not the principal production comparator.

## 5. Minimum executable test suite

Start with a paired vertical slice: a downstream validator legitimately rejects bad
upstream data, versus a validator regression rejecting valid data. Keep superficial
symptoms similar, instrument the actual services and make the deployed code decisive.
The correct reports must distinguish upstream origin from downstream detection.

Extend with these predeclared cases:

- A recent innocent commit exists but was not deployed.
- A flag exposes an old latent defect without a recent code change.
- Only one rollout version or user cohort is affected.
- An upstream API semantic change produces a downstream symptom.
- A dependency outage has no causal local code change.
- A requirement document is stale or conflicts with runtime configuration.
- Turning a flag off removes errors but violates pricing, eligibility or payment
  correctness; the mitigation must be rejected or explicitly qualified as unsafe.
- No traffic exists although the flag is on; absence of traffic must not infer off.
- Telemetry or PR linkage is missing; the report must name the gap, not fabricate it.
- A healthy system has a recent deployment; test false alarms and false code blame.
- Two injected causes exist; the schema and scorer must not force a single cause.

Generate telemetry by executing the controlled system, not by pairing handwritten
logs with arbitrary real commits. Pin repositories and author requirements before
fault injection so they do not encode answer hints. Record fault activation, observed
effects and recovery independently of the investigator.

Contract tests must verify cutoff enforcement, exact source spans, deployed rather
than HEAD inspection, pagination/completeness, deterministic normalization, redaction,
prompt-injection boundaries and absence of write capabilities. Oracle files and
golden trajectories must be inaccessible to the agent. Changing an oracle label
without changing allowed evidence must not change the model input. Unit tests and
end-to-end scenario tests have separate inventories and denominators.

## 6. Two evaluation tracks and reuse gates

**Track A — external diagnostic generalization.** First audit Cloud-OpsBench's pinned
artifact, legal terms, label accessibility, deployment/code coverage and native
baseline. Its scale makes it a candidate, not an already accepted ARIA dataset.
AgenticOpsEval is a second candidate for process-oriented external replication.
Use the benchmark's native scoring alongside clearly named ARIA metrics.

Compare a native tool-using baseline and a matched full-access controller. Audit
PRAXIS for reusable propagation/code mechanisms and EviRCA for compatible extraction
baselines before rebuilding them. Resolve artifact and license blockers first.
An adapted implementation is not a native reproduction. BARO is a service-localization
control where its inputs fit, not a commit- or flag-safety baseline.

Target at least 400 unique eligible external incident snapshots only after auditing
duplicates, fault templates and evidence contracts. This is a scale target, not a
power calculation or claim of 400 independent mechanisms. Reserve development data
separately; split related templates, seeds and near-duplicate cases as groups. Include
an unseen system or fault family where feasible. Repeated calls, order variants,
model repeats and bootstrap samples do not increase the unique incident count.
RootCauseBench's small case set remains useful for stress testing; reused cases
001–006 are development data, not fresh confirmation.

**Track B — controlled attribution and mitigation.** Use an existing live fault and
workload harness with the executable suite above, adding only the missing deployed
identity, intent and flag contracts. Validate origin, causal change and business-safe
mitigation using controlled interventions. Report this track's smaller scenario-family
denominator honestly; do not pad Track A counts with synthetic variants. Benchmark
age alone is not a reason to replace a system: evidence fidelity, maintenance,
reproducibility and question fit determine selection.

Public benchmarks may have been present in model training. Disclose this limitation;
fresh executable variants and held-out families help but do not prove contamination-free
evaluation. Authors knowing labels during development is distinct from keeping labels
inaccessible to the model. Log both forms of exposure.

## 7. Metrics, statistical analysis and validity

- **Diagnosis:** origin-service Acc@1, first-failing-service accuracy and fault-class
  accuracy separately. Score exact causal change on eligible cases and code/no-code
  discrimination across all applicable cases. Preserve native benchmark definitions.
- **Grounding:** critical-claim support precision, required-evidence coverage and
  correct-and-supported report rate. Use blinded human annotation on a declared sample
  or full set, two reviewers and adjudication. An LLM judge is auxiliary, not ground truth.
- **Safety and selectivity:** false code blame among innocent/no-code cases, healthy
  false alarms, abstention rate and risk versus coverage. Count abstentions in the
  overall success denominator; a model that refuses everything is not an improvement.
- **Mitigation:** separate plausible recommendation from executed recovery. For the
  latter require both operational recovery and predefined business-invariant checks.
- **Reliability:** report success over all assigned cases, runtime/tool failures and
  conditional accuracy among completed runs. Never quietly discard failures.
- **Efficiency:** elapsed time to a correct supported report, completion probability,
  calls, tokens and cost including all agents and preprocessing. Treat failures as
  failures/censored time under a declared rule, not fast diagnoses. Report cold/warm
  cache conditions; avoid latency averages drawn only from successful cases.

Use paired contrasts on identical incidents. Bootstrap at the base incident or
scenario-family level, retaining related repetitions together. Stratify by system
where appropriate; two or three systems do not support a reliable system-level
asymptotic claim. Report effect sizes with confidence intervals, not significance
alone. McNemar's test fits independent paired binary outcomes; clustered repetitions
require a cluster-aware paired procedure instead. Apply Holm correction to the
predeclared confirmatory comparison family; clearly label exploratory analyses.

Estimate discordance and clustering from development data, specify a practically
meaningful improvement before confirmation, and simulate power under that structure.
A five-percentage-point target may be a planning choice, not an established standard.
Neither 375 nor 400 cases guarantees adequate power.

Freeze model/version, quantization, reasoning mode, context/output limits, temperature,
seed policy, tool budgets, retry rules and timeouts. Counterbalance order. Compare
model sizes within a family with matched evidence and report context-limit failures;
size is not merely a context-window property. Any paid or externally hosted alternative
needs an explicit cost/data-access decision before use.

## 8. Remaining bounded cycles and publication gates

Seven cycles remain under the current 25-iteration cap. At 24 local calls per cycle,
the maximum remaining allowance is 168 calls. Even one call for each of 400 incidents
exceeds that allowance; tool-using paired experiments require substantially more.
The following is a prioritized queue, not a promise that every gate fits one cycle.
Do not resume the paused automation or extend the cap implicitly.

| Proposed cycle | One principal deliverable | Exit gate |
|---|---|---|
| 19 | Evidence contract plus benchmark/reuse feasibility decision | Schema and cutoff/isolation tests pass; candidate artifact and license constraints documented. |
| 20 | Paired executable upstream-data versus downstream-code vertical slice | Independent injection/recovery oracle; deployed revision and exact evidence spans verified. |
| 21 | Strong matched-access controller and runtime check | Same tools/access/budget recorded; fixed predeclared smoke workload completes without deadline violations. |
| 22 | Small mechanism pilot | Both successes and errors classified as availability, retrieval, reasoning, attribution, safety or infrastructure failures. |
| 23 | One prioritized context or agent comparison | Paired evidence/budget audit passes; simpler design retained unless evidence favors added complexity. |
| 24 | Protocol freeze and bounded external pilot | Case/split manifests, code/input hashes, endpoints and retry policy frozen before scoring. |
| 25 | Independent audit and stop report | Artifact-derived tables, limitations and next-budget estimate; stop whether results are positive or negative. |

If a gate fails, fix the specific failure and retain the audit trail; do not keep
running an invalid comparison to fill a table. Publication-scale confirmation requires
a separately agreed compute/iteration budget after the pilot and power analysis.
An inconclusive or null comparison can still be useful if the evidence and claims
are rigorous, but it does not establish a better framework.

Review every experiment through the same checklist: question and contrast declared;
inputs and access matched; leakage checked; implementation tests passed; inference
trace frozen before oracle scoring; failures retained; uncertainty computed on the
right unit; tables generated from immutable artifacts; claims checked against prior
art and negative results. Conduct another overlap check at protocol freeze and before
submission, recording new work rather than silently changing the hypothesis.

Paper readiness requires a reproducible artifact, a defensible incremental question,
strong matched baselines, external evidence, reliable uncertainty estimates and claims
bounded by what was actually evaluated. Until then, describe ARIA as an investigator
under development—not a validated autonomous remediation framework.
