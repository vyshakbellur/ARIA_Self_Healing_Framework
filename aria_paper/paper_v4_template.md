# Faithful, Shuffled, or Just Labels? Testing Structural Context in LLM-Based Microservice Diagnosis

Working manuscript. Baseline breadth and external validity remain incomplete.
Within-family replication is complete. Build with
`python scripts/generate_confirmation_paper_assets.py`.

## Abstract

Dependency graphs are increasingly incorporated into large language model (LLM)
systems for root cause analysis. However, adding structural context changes both
the available service labels and the dependency relations, making an ordinary
graph-removal ablation insufficient to isolate the value of correct edges. We
study four paired conditions: telemetry only, labels only, faithful directed
topology, and shuffled topology preserving node degrees and weak components.
Topology and candidate vocabularies are constructed from held-out pre-fault
traces. The completed confirmation does not establish a reliable service
localization benefit from faithful edges over labels or shuffled edges for either
tested model. We release a reproducible context intervention and evaluation
pipeline, with failures retained in the denominator and inference accounting for
repeated faults within services. The findings are restricted to the evaluated
single-pass prompting setup and do not establish equivalence or universal
irrelevance of topology.

## 1. Introduction

A dependency graph can help an engineer connect a local fault to symptoms in
other services. It can also organize an automated agent's retrieval and
investigation. These uses motivate testing whether merely providing a graph in
a prompt enables an LLM to use its correct relationships during diagnosis.

The presence of a graph and the semantic correctness of its edges are different
experimental variables. A comparison against telemetry alone changes the
explicit service inventory, the prompt's length and format, and its relations.
We ask whether faithful dependency edges improve top-1 service localization over
the same service labels or a graph with incorrect edges and matched structural
properties. This is an intervention on supplied context, not an intervention on
the running system and not a claim to identify physical causal edges.

The contribution is a controlled evaluation design and its empirical result.
The implementation supplies auditable case selection, topology provenance,
negative controls, and paired uncertainty estimates. It does not evaluate
remediation, incident recovery time, or autonomous operational safety.

## 2. Related work and scope

[RCAEval](https://arxiv.org/abs/2412.17015) supplies the benchmark and canonical
baselines reused here. [OpenRCA](https://openreview.net/forum?id=M4qNIzQYpd)
establishes a broader enterprise telemetry task with a tool-using RCA agent.
[GALA+](https://arxiv.org/abs/2608.08968) uses graph-guided multimodal
investigation, while [RCLAgent](https://arxiv.org/abs/2605.14866) organizes
recursive agents along trace structure. Their graph-based execution mechanisms
are richer than the static topology text evaluated here; our result does not
refute their system-level improvements.

[DiagGuard](https://arxiv.org/abs/2608.21310) studies evidence use and propagation
through diagnostic trajectories. Our endpoint measures do not establish that a
correct service label arose from a correct reasoning process. General LLM graph
research also studies reliance on structure, labels and features, including
[Actions Speak Louder than Prompts](https://www.microsoft.com/en-us/research/publication/actions-speak-louder-than-prompts-a-large-scale-study-of-llms-for-graph-inference/).
We therefore make no claim to invent graph perturbation tests in general.

The [propagation-aware benchmark study](https://operationspai.github.io/revisiting-rca-evaluation/)
questions whether existing RCA benchmarks distinguish sophisticated methods.
External evaluation is an open requirement for broader claims from this study.

## 3. Experimental design

The authoritative design and population are in
`docs/experiments/context-fidelity-protocol.md`. Service vocabulary and topology
come from disjoint calibration cases, using pre-fault traces. Trace-observed
dependencies may be incomplete; the term faithful refers to this frozen
observation process, not to a complete oracle graph.

The four treatments share telemetry summaries, prediction instructions, model
configuration, and incident identity. Telemetry-only prompts still contain
service names within metric identifiers; they do not remove all label evidence.
The labels-only treatment adds an explicit inventory. Shuffling preserves the
node set, edge count, each node's directed degrees, and weak components, while
altering edge identities where feasible. It does not preserve every possible
graph statistic, and degree/component preservation may retain diagnostic cues.

The primary endpoint is exact service AC@1 with unconditional denominators.
Fault classification and joint correctness are separate secondary endpoints.
The primary contrasts compare faithful with labels-only and shuffled topology.
The analysis uses cluster bootstrap intervals and cluster sign-flip tests,
with Holm adjustment within each model's pair of primary comparisons.

## 4. Confirmatory results

{{CONFIRMATION_TABLES}}

![Primary service-localization effects](primary_effects.png)

No primary comparison meets the prespecified adjusted threshold. Opposite
directions of model point estimates are descriptive; they are not themselves a
formal model-by-treatment interaction test. The results neither establish an
edge benefit nor prove that the treatments are equivalent.

## 5. Canonical baseline comparison

{{BASELINE_TABLE}}

{{BASELINE_EVALUATION}}

## 6. Follow-up work

The Gemma within-family replication and external benchmark are governed by
`docs/experiments/readiness-followup-v1.md`. They were initiated after inspection
of the primary results. The completed Gemma 3 12B replication uses the same
400 cases and four treatments as Gemma 3 4B, with matched prompt and context
hashes. Neither within-12B primary service contrast nor either direct
size-by-treatment interaction meets its separate two-test Holm threshold.
Two sizes do not identify a capacity threshold, and these results do not
establish equivalence. External benchmark evaluation remains pending.

The 12B execution was interrupted after 271 saved case blocks and resumed
from the stored specification. Saved outcomes, including inference failures,
were retained unchanged. The original exit cause is unknown; missing original
request-level logs prevent ruling out partial work on the first uncheckpointed
case. The recovery record and final artifact hashes accompany the experiment.

## 7. Limitations

The completed primary study covers two local models, two systems, one prompt
format, one metric budget, and a small number of service clusters. Public data
may have appeared in model training. Topology coverage is incomplete, and the
shuffled control may retain useful structural information. A null accuracy
contrast cannot identify whether edges were ignored, redundant with telemetry,
or used without changing the top-ranked service. Single generation settings do
not estimate run-to-run variation. The baseline input representations differ,
and no external benchmark result or published LLM-framework reproduction is
yet included. No autonomous remediation claim is supported.

## 8. Conclusion

Correct edge identities did not reliably improve service localization in the
tested prompting setup. Controlled graph corruptions and explicit label
controls help distinguish this question from overall graph-augmented system
performance. Further model and benchmark replications will determine the
generality of the finding.
