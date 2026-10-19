# Publication gates after the investigation reset

## Decision

ARIA's new investigation workflow is development software, not a demonstrated
publication contribution. Do not promote it to a confirmation study merely by
increasing repeated calls. Preserve the older frozen topology results separately.

The candidate question is: **When does deployment-grounded, cohort-aware evidence
selection improve causal attribution at a fixed investigation budget, without
increasing false blame of innocent changes?** This is a hypothesis to test, not a
novelty or efficacy claim. Tool calling, multimodal retrieval and commit attribution
are already represented in prior work.

## Prior-art check, September 24

| Work | Verified overlap | Implication for ARIA |
|---|---|---|
| [EviRCA](https://arxiv.org/abs/2609.19825) | Deterministic multimodal evidence extraction and read-only reasoning tools | Do not claim these primitives as novel; native reproduction remains uncompleted. |
| [Between Promise and Pain, APSys 2025](https://alessandrocornacchia.github.io/assets/pdf/apsys25-llm-failure-analysis-cornacchia.pdf) | Code/document retrieval and agent failure analysis | Repository context alone is not a contribution. |
| [RootCauseBench](https://github.com/edgedelta/root-cause-bench) | Telemetry plus commit/deployment context, innocent-change decoys, and no-code-cause controls | Audit and reuse before designing a competing benchmark. Public repository, not independently reproduced or established here as a peer-reviewed paper. |
| [AIOpsLab](https://github.com/microsoft/AIOpsLab) | Deployment, workload, fault injection and agent evaluation infrastructure | Prefer reuse of orchestration/fault mechanisms to implementing another platform. |

RootCauseBench HEAD resolved with `git ls-remote` to
`7e91ecdde0cb682673254dbaef2ed726f4808b18`. Its README describes 36 scenarios,
including reconstructed incident classes and some injected faults, and declares
Apache-2.0. Do not label its full population real production incidents or compare
leaderboard numbers directly to ARIA. Audit the pinned license, grader, visible
data, reconstruction provenance and split before importing. The dataset README
and top-level description differ in some grading details; implementation must
settle the contract. No external benchmark scores were reproduced in this turn.

Read-only pinned-tree check confirmed 36 ground-truth files, an untruncated tree,
and a LICENSE blob. One pinned grader was inspected (not executed):
`datasets/rootcausebench/ai-agent-registration-missing/tests/test_outputs.py`.
It accepts a culprit prefix of at least seven characters, but checks decoy hits
by exact string membership. Consequently a shortened decoy SHA can evade that
secondary penalty. Its comment calls prefixes unambiguous, but the inspected
predicate does not check uniqueness among candidate commits. Audit all graders
before generalizing. Preserve native scores for replication; report a separate,
clearly labeled full-hash/unique-candidate normalization check for ARIA. Never
silently change an upstream metric and call it canonical.

## Sprint gates (one completed gate before the next)

### 1. Functional investigation, not accuracy tuning

Use the four already-seen local cases only for development. Save every attempt.
Require model-specific interface controls before new inference. Check genuine
tool use, valid healthy/unknown distinctions, missing-evidence handling and
traceable output. Do not pass merely because JSON parses. Compare the same fixed
workflow across installed same-family sizes before more prompt variants. If the
model cannot use tools, test a deterministic evidence-acquisition baseline rather
than attributing the problem to inadequate context length.

Acceptance: a completed causal investigation with supporting code/deployment
evidence; correct non-code and healthy controls; no unsupported rollback/default
price proposals in human review. Passing these authored examples is an engineering
gate, not an estimated deployment accuracy.

### 2. External artifact and provenance audit

Audit RootCauseBench's pinned schema and canonical grader without exposing tests,
oracle solutions or scenario directory names to the model. Separate native
benchmark replication from an ARIA adapter experiment. Record license, known
public exposure, exact denominators, missing modalities and generator assumptions.
Do not silently convert arbitrary metrics into ARIA's request/error counters.

For the installed OTel demo, bind deployed images to actual source revisions
before claiming code-grounded evaluation. Existing image digests and upstream
version tags do not prove that binding. Execute fault and recovery probes only
inside the local lab, retain all transition failures, and preserve raw OTLP
evidence. Injector/flag names, ground truth and post-recovery observations must
not appear in diagnostic inputs. No need to infer topology when a service map is
available. Avoid running the VM and large local models concurrently on this host.

Acceptance: adapter contract tests plus one code fault, one non-code fault, an
innocent-change control and a healthy control from a real running application;
independently checked truth and business outcomes. These remain development data.

### 3. Matched comparison and preregistered confirmation

Keep architecture, inventory and available logs/metrics/traces in realistic
baseline inputs. Compare deployment/code context availability separately from
retrieval policy. Include matched static evidence, deterministic retrieval and
canonical upstream baselines where compatible. Match inference options, evidence
budgets and scoring; report actual tokens, model digest, elapsed time, tool calls,
timeouts, rejected diagnoses and abstentions. No selective retries.

Split by fault mechanism/commit family and system BEFORE inspecting outcomes;
cohort/load repetitions of the same bug remain in the same split and cluster.
Hold out a second system or independent fault families. Scaling past 375 runs is
useful only with an explicit count of distinct incidents, fault families, systems,
repeated workloads and model trials. Choose sample size for a declared useful
effect/precision using pilot variance, not for reaching significance.

Primary endpoints: originating-service accuracy and exact causal-commit accuracy
reported separately, false commit attribution on no-code controls, and healthy
false alarms. Report time-to-correct diagnosis with unresolved/budget-exhausted
cases retained; do not average latency only over successful cases. A null answer
on a no-code control is not a causal-commit hit. Secondary: affected-service/cohort
localization, evidence entailment, calibrated abstention, business-invariant
preservation of proposed mitigations, and inference/tool cost.

Freeze hypotheses, model settings, adapters, selection rules, cluster definition,
primary contrasts and multiplicity family before confirmation. Use paired,
cluster-aware uncertainty; repetitions are not independent incidents. Generate
all tables from hash-checked artifacts. Negative outcomes must survive unchanged.

### 4. Paper decision

Proceed to submission framing only when the matched external evaluation supports
a useful, reproducible claim beyond the overlaps above. A rigorous negative
finding can also support a paper if externally replicated and explanatory.
The natural current framing is software-engineering/reliability evaluation; ARR
requires a distinct generalizable NLP/LLM contribution. No autonomous-remediation
or developer-time-saving claim without separate action/human evaluation.

This is a finite sprint sequence, not a promise of significance or acceptance.
