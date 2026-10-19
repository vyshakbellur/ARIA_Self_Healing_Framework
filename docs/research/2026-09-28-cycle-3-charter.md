# ARIA cycle 3: analytical research campaign

Authorized September 28, 2026: up to 25 substantive iterations, checked every
25 minutes. Prior cycles and their frozen results remain unchanged. A fresh
experimental track is authorized; deleting history or rewriting results is not.

## Goal and decision standard

Determine whether an explicit evidence-verification policy improves supported
change attribution and business-safe recovery over a capable ordinary coding
agent with equivalent evidence, tools and aggregate budgets. Novelty and efficacy
are hypotheses, not established properties. An honest no-go decision is a valid
campaign outcome. Publication cannot be guaranteed within an iteration allowance.

The authoritative counter is
`/Users/vyshakathreya/Documents/Codex/2026-08-25/critique/aria-research-cycle-3.json`.
The existing heartbeat is `aria-novelty-watch`. Never use cycle 2's ledger to count
cycle 3. Pause the heartbeat at 25 completed iterations and write final synthesis.
Do not silently reset or extend the count. An unchanged blocked wake is not a
substantive iteration. Pause earlier when no safe useful work remains.

## Every iteration is a decision, not a batch

Before acting, read the ledger and last report. Reconcile any active iteration or
running process; never overlap experiments. Write a short protocol specifying:

1. Question and competing explanations, including implementation failure versus
   hypothesis failure.
2. Evidence already available and what remains uncertain.
3. Smallest discriminating experiment or audit; explain why it changes a decision.
4. Expected observations under each explanation, acceptance/falsification criteria,
   safety constraints, resource limits and test scope.
5. After execution: actual results and artifacts, deviations, limitations, and an
   explicit continue/change/pivot/stop decision with rationale.

Scheduling amendment authorized September 28: the 25-minute heartbeat is a fallback
check, not a delay between iterations. After completing and checkpointing an
iteration, immediately begin the next justified iteration in the same active run
when safe and useful. Do not sleep or end work solely to wait for the timer. Never
overlap work; reconcile active work if another wake arrives. Stop chaining on a
necessary blocker, resource limit, absence of safe useful work, or iteration 25.
This scheduling amendment is not itself a research iteration.

Use bounded work normally under 20 minutes per iteration. Continue long legitimate jobs
across wakes using recorded process/run IDs; do not rerun them just to fill a slot.
No repeated prompting without a new testable explanation. Two uninformative repeats
of the same approach trigger a design review, not a third automatic retry. Do not
optimize until statistical significance. Review the campaign at iterations 5, 10,
15 and 20; these are checkpoints, not a mandate to run through a failed gate.

## Ordered gates (progress depends on evidence)

### A. Novelty and codebase fit

Compare PRAXIS, EviRCA, RCAFlow, OpsHarness, RootCauseBench and relevant newer work
using primary sources and available implementation artifacts. Distinguish a paper
claim, code inspected, method reproduced, and unavailable artifact. Include vendor
overlap without treating vendor claims as independently measured results.

Deliver a claim-to-prior-art matrix with a precise proposed difference and possible
falsifiers. Generic multimodal RCA, Git attribution, staged evidence extraction,
innocent commits, hashes, counterfactual testing and fix validation are not presumed
novel. If a proposed contribution is already covered, reuse it and test a narrower
question, or record a no-go. Recheck literature at major design pivots and before
freezing claims, not mechanically every wake.

Choose codebases by license, reproducible build, realistic workflow, actual Git
history/deploy identity, observable logs/metrics/traces, independent business
invariants, fault diversity and local runtime cost. Pin exact commits. Separate
authored faults from historical defects. Never manufacture PR intent or requirements.
Use public/synthetic materials only; enterprise screenshots are not a dataset.

### B. End-to-end feasibility and strong baseline

Verify healthy workload, fault, collection and recovery in an isolated environment.
Capture error counts with request denominators/time windows, affected cohorts,
deployment SHAs/config/flags, logs, metrics, traces and repository evidence. Avoid
packets that already select the causal file for the agent. Give agents read-only
investigation tools and executable sandbox repair tools only when isolation works.
Evaluator ground truth and recovery labels must be inaccessible to the agent.

Compare the same capable tool-using agent in three arms: ordinary investigation,
simple verification-checklist prompt, and proposed ARIA policy. Equal accessible
evidence and comparable aggregate budgets; report actual costs. Existing native
methods form additional comparisons where task/output contracts genuinely match.
Do not pass off an adapted method as canonical. Weak local models can validate
plumbing but cannot establish competitive value. Hosted API spend or credential
access is not authorized by this campaign; request a specific choice/budget if
needed, continue independent offline work, and pause if this becomes indispensable.

### C. Discriminating development pilot

Start with a small diverse paired family set, including no-code/healthy controls,
wrong deployed version, similar symptoms with distinct causes, and symptom-hiding
repairs. Select mechanisms for operational relevance, not because ARIA wins them.
Record what evidence distinguishes each pair; observationally indistinguishable
cases should permit uncertainty rather than require impossible diagnosis.

Measure service, repo/file, deployed change and causal mechanism separately. Score
supported attribution, false blame, abstention/coverage, validated recovery,
regressions, latency, calls and tokens. Model-proposed repairs must actually run
against independent operational and business tests before claiming recovery.
If baseline saturates the pilot, do not add complexity merely to obtain a win.

### D. Freeze and confirmation

Only after a meaningful pilot signal and novelty gate: freeze case inclusion,
method/prompt/tools, model configuration, primary endpoint, budgets, adjudication
rubric, statistical plan and held-out repositories/families. Determine sample size
from independent units and a practically meaningful effect, not a target number
of repeated requests. Keep development data and held-out data disjoint. Do not tune
on confirmation results. Use paired comparisons, family/repository-aware uncertainty
and multiplicity handling where appropriate. Report failures and timeouts under
predeclared rules. Generate tables directly from preserved artifacts.

### E. Synthesis and hard stop

State supported contribution, overlap, negative findings, limitations and readiness.
No human/customer time-savings claim from agent runtime alone. No autonomous
production remediation claim from laboratory restoration. Stop at 25 even if
results are negative or confirmation is incomplete.

## Test strategy

Testing Strategy skill informs distinct layers: unit tests for evidence/policy
logic; integration tests for collection, repo routing and deployment binding;
end-to-end healthy/fault/recovery tests with independent business invariants; and
separate agent-efficacy experiments. A pytest/JUnit count is never an incident
success count. Hashes are provenance checks, not semantic or causal validation.
Reuse working collectors/tests; do not rewrite architecture without a measured need.

## Resource and safety limits

September 28 user amendment: OpenAI and Gemini API use authorized up to $5 TOTAL,
including smoke tests, retries and all remaining iterations. Local project key
discovery authorized; both entries found in Infinitus .env. Load only the two needed
values without printing/copying them or using other project secrets. Public/synthetic
pilot evidence only; no private screenshots or unrelated project data uploads.
This supersedes only the earlier paid-API and credential-discovery prohibitions.
Shared authoritative budget database:
`/Users/vyshakathreya/Documents/Codex/2026-08-25/critique/aria-cycle3-paid-budget.sqlite`.
Never reset it. Use tested reservations before EVERY hosted request, constrain
request upper bounds, settle verified usage, retain uncertain charges. No retries
without new reservations. Metadata access is not a generation smoke pass. Provider
errors require bounded diagnostics and cooldown, not batch retries.

Use existing approved local tools and isolated benchmark environments. Start with
small runtime smoke tests; no model batches if the rendered prompt/tool/output
contract or inference runtime is broken. Initial operational ceiling: 12 local
inference calls per iteration and 120 for this campaign, including smoke calls;
reduce or stop based on usefulness. This is a conservative execution limit, not a
statistical sample-size target. Do not increase silently. Record all calls.
Do not run the benchmark VM alongside memory-heavy local inference. Bound process
timeouts and disk/resource growth. Preserve unrelated work and old runs. No paid
services, private uploads, production changes, external messages, submissions,
destructive cleanup or automatic production fixes.

## Iteration 1: initial audit and campaign initialization

Question: Is a clean-slate implementation needed before a discriminating pilot?
Alternative explanations: (a) benchmark foundation is unusable; (b) foundation is
usable but experimental comparison and novelty definition are inadequate.

Read cycle 2 final report and ledger; inspected main worktree and three local source
checkouts. Main ARIA worktree has extensive existing modified/untracked material;
preserve it. OpenTelemetry Demo, Online Boutique and Train Ticket checkouts reported
no local modifications. Local pins:

| Candidate | Local commit | Initial role/decision |
|---|---|---|
| OpenTelemetry Demo | b74a7bc7bbe66099c61951f42b24dab8b6f02d18 | Primary candidate; reuse validated capture foundation, audit before new cases |
| Online Boutique | 34ffea9175946982c3088ed84994fe6019ad6e92 | Existing alternative; shared lineage means not automatically independent replication |
| Train Ticket | 313886e99befb94be6cd45f085c98e0019f59829 | Potential richer stack; build/resource cost not revalidated |
| Spring Petclinic Microservices | Not locally pinned | Candidate second stack; assess reproducibility before adoption |

Opened current official repositories:
[OpenTelemetry Demo](https://github.com/open-telemetry/opentelemetry-demo),
[Spring Petclinic Microservices](https://github.com/spring-petclinic/spring-petclinic-microservices),
[Train Ticket](https://github.com/FudanSELab/train-ticket).
Current upstream availability does not establish that our pins are current or that
every protocol is supported. Do not upgrade archived runs in place.

Outcome: evidence favors (b). Begin a fresh protocol/ledger, not a destructive
rewrite. Codebase selection remains provisional until artifact-level fit audit.
No new model experiments or efficacy results this iteration; no benchmark VM start.
Next: artifact-level novelty matrix and codebase scoring, with a clear go/no-go
research question and an honest strong-baseline access assessment.
