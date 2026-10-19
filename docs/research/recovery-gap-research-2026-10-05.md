# Prior-work gap and six-case development admission: interim decision

Date:2026-10-05. New user-authorized research; cycle5 remains closed. No recurring
automation restarted. No paid model calls or live container captures this turn.

## Finding: reject the broad proposed novelty

The previous suggestion to study diagnosis-to-action failure was insufficiently
differentiated. [R2Act](https://arxiv.org/html/2607.04623v1) explicitly studies this
gap, typed operation/target validity and validity-gated live replay. Its reported
replay metric combines offline validity with observed recovery, so alternative
effective actions and validity labels must be distinguished when comparing it.
This is not evidence that its labels or reported scores are wrong.

[MicroRemed](https://arxiv.org/html/2511.01166v1) executes generated playbooks and
includes iterative verification in ThinkRemed. [AIOpsLab](https://github.com/microsoft/AIOpsLab)
already offers interactive mitigation environments. Adding an execution or verifier
stage is not an established ARIA contribution.

Further near neighbors materially constrain the gap:

- [ORCA](https://arxiv.org/html/2608.17018v1): telemetry-grounded code/configuration
  patches, semantic checks, oracle integrity and telemetry replay. Code-to-repair
  plus verification is covered, not a new ARIA claim.
- [DBA-Bench](https://arxiv.org/html/2607.22165v1): live database interaction,
  outcome-first evaluation and safety constraints. Correctness beyond a diagnosis
  is not novel in the adjacent database domain either.
- [Cast](https://arxiv.org/abs/2602.00972): multifaceted resilience oracles.
  Functional recovery checks themselves are established testing practice.
- [PRAXIS](https://arxiv.org/html/2512.22113v3),
  [EviRCA](https://arxiv.org/html/2609.19825v1),
  [RCAFlow](https://ojs.aaai.org/index.php/AAAI/article/view/36991), and
  [OpsHarness](https://arxiv.org/html/2608.25661) constrain claims about code-aware
  diagnosis, deterministic evidence extraction, workflows and adaptive harnesses.

This is targeted primary-source research, not a completed systematic review or
native reproduction of all frameworks. Newly inspected papers' claims are not
independently validated results. Repository availability for every method is not
established. Do not infer absence of a capability from absence in an abstract.

## Concrete implementation evidence, not yet a field-wide novelty claim

Inspected MicroRemed `chaos/check_status.py` at commit
`f579d32279188ea9e5843877d3311d8d7b4ea2c3`:
[pinned source](https://github.com/LLM4AIOps/MicroRemed/blob/f579d32279188ea9e5843877d3311d8d7b4ea2c3/chaos/check_status.py).

Executed isolated native-function probes with fake Kubernetes inputs, no imports
of upstream runtime modules, no real kubectl execution and no copied source file:

1. A Running pod without a Ready condition returns true from the readiness helper.
2. CPU recovery returns true when the reported main container lacks a CPU limit;
   the ratio check is skipped even with a reported999m usage. This is unverified
   recovery, not proof of actual overload.
3. Configuration recovery depends on CPU and memory predicates; a branch probe
   confirms both succeeding is sufficient. It does not query business responses.

Reproducer: `scripts/research_recovery_gap_probe.py`.
Evidence: `experiments/runs/recovery-gap-audit-2026-10-05-v1/verifier-probes.json`.
Fetched source SHA256 `3f13832a804e2b5e74efd25949f7998a8e868471e10d976f0786dac3597e2365`.
These establish specific code behaviors, NOT a live benchmark failure, published
score inflation, six incidents, or superiority of ARIA. The configuration branch
probe substitutes its resource predicates; it is not an integrated execution.

## Narrow candidate research question

How often do recovery acceptance predicates disagree with independently measured
user-visible recovery, and can that disagreement alter agent rankings or stopping
decisions across fault families?

Measure the SAME proposed/executed action under native acceptance and an external,
prespecified oracle: functional outputs, affected journey completion, unaffected
control journeys, data preservation and sustained recovery. Unknown/missing
observations must remain unknown, not success. Also measure false rejection:
alternative effective mitigations may not match expected actions.

What is established: one implementation has concrete predicate limitations.
What is not established: prevalence, practical impact, model ranking changes,
cross-framework novelty, or a useful new ARIA intervention. Those require native
verifier reproduction plus independent end-to-end checks. An ordinary verifier
bug fix alone is not a research paper. Avoid giving an ARIA arm evaluator-only
business truth while withholding usable requirements/tests from the baseline.

## Six development slots: admission status, not six completed cases

| Slot | Mechanism and recovery oracle | Current evidence | Admission gap |
|---|---|---|---|
| D1 | Code-induced price corruption; correct amounts after code rollback plus unaffected product checks | Cycle5 mixed source-bound capture and ordinary diagnosis exist | Mixed snapshot is not a new repair execution; need matched recovery run and full-repository interface |
| D2 | Persistent data corruption; restore exact affected data, preserve control records | Cycle5 data capture; saved-data audit rerun passed | New common agent/action interface not evaluated |
| D3 | Wrong currency RPC endpoint; EUR restored while USD remains correct | Cycle4 config capture; saved-data audit rerun passed | Reference source not attested to prebuilt image; old prompt/tool budget differs |
| D4 | Feature flag rejects one product; disable flag restores target, control unchanged | Cycle4 flag capture; saved-data audit rerun passed | Predecision model view and ordinary-agent run still needed; deliberately easy positive control |
| D5 | PostgreSQL lock; reads restored, data unchanged and no remaining blocker | Cycle5 Coroot capture and ordinary diagnosis; separate real timeout controls | No full application Git history; evaluator cleanup is not execution of agent's action |
| D6 | Independently sourced resource/dependency case on a third application | Not yet selected or executed | Must inspect native verifier and hardware needs before admission; do not turn missing-Ready unit probe into an incident |

Healthy and noncausal-change controls are required within this set, not counted
as a sixth independent fault. Five existing mechanisms span only two application
codebases. No six-case common-protocol study is admitted yet. The flag, config and
data rechecks executed actual offline admission functions against old captures;
they did not recapture the live environment or make old cases held out.

## Ordinary-agent failure categorization so far

Reuse prior trajectories as historical evidence, not freshly comparable trials:

- Local code: main mechanism and culprit commit correct; no executed model repair.
- Local data: non-code cause correct; forced context finalization and chronology
  qualification, not established causal diagnosis failure.
- Wrong endpoint: ordinary diagnosis and scoped restoration proposal correct;
  forced finalization, incomplete trace/instance chain and source uncertainty.
- External lock: main diagnosis correct; prevention/action sufficiency qualified
  by subsequent evaluator SQL controls; forced finalization. Not a wholly wrong
  or unsafe report.
- Flag and third-application slot: no new ordinary-agent result available.

For a new common evaluation, freeze failure labels before scoring: environment/
capture invalidity; evidence unavailable; available evidence not retrieved;
unsupported inference; wrong service/mechanism/commit; underspecified action;
wrong action/target; execution failure; false recovery declaration; regression;
budget/provider failure; justified abstention. Allow multiple labels. Report
evaluator assumptions separately from agent mistakes.

## Intervention decision and next executable gates

**No new agent intervention justified yet.** Continue the verifier-validity audit
as measurement work. First reproduce native checks on actual baseline, fault and
recovery states; confirm any disagreement with independent business outputs.
Then admit D6 and complete the shared evidence/action boundary for all six. Only
then run an ordinary agent prospectively. Keep the upstream verifier blind to
our desired conclusion and retain native expected success cases as controls.

A candidate intervention, only if repeated false recovery is observed, is to
require an explicit recovery claim with executable functional and non-regression
witnesses before termination. Compare against an ordinary agent given the same
requirements, tests, tools and cost. Benchmark scoring remains evaluator-owned.
Generic verifier loops are already prior art; benefit and narrower differentiation
must both survive before claiming a new method.

Budget freshly read: original$5 cap, estimated settled$2.517493, unresolved$0.13,
available$2.352507; protected evaluation allocation$1.50. No funds spent this turn.
Do not silently lower reservations or pretend historical cost means all six new
trajectories are guaranteed affordable. No automation reset, production actions,
upstream modification or external issue filing. Testing-strategy/debug skills
guided isolated probes and admission boundaries; documentation skill used for
this evidence-linked research record. All three probe assertions and three saved
capture admission rechecks passed; whitespace check passed. Full suite not rerun.
