# Cycle 3 iteration 3: recovery reuse gate

## Prior-art findings

[R2Act](https://arxiv.org/html/2607.04623v1) specifies typed operations, targets and
optional configuration/dependency fields. Its validity check uses admissible and
valid/invalid plan sets; live replay also checks service health. Its published
instance uses controlled infrastructure/network faults. The reviewed method does
not demonstrate a paired mixed-source-version/cohort experiment, but this is not
proof that the schema cannot support one. The paper points to supplementary
material; a usable native implementation link was not located in the HTML or
targeted search. No reproduction claimed. Evidence exposure needs auditing before
reuse because records include injection metadata and pre/during/post phases.

[MicroRemed](https://github.com/LLM4AIOps/MicroRemed), pin
`f579d32279188ea9e5843877d3311d8d7b4ea2c3`, has executable remediation plumbing.
Inspected runner, dispatcher and complete `chaos/check_status.py`, without running
its cluster setup. Its dispatcher receives root cause and failure category, unlike
an unrestricted diagnosis task. Readiness/resource/network checks are not a general
business-correctness oracle. Repository tree had no top-level license file; confirm
reuse terms before vendoring code. This is an interface audit, not native execution.

## Focused checker experiment

Audit extension: after inspecting a suspicious pure readiness predicate, executed
only that AST-extracted function with six synthetic objects. No Kubernetes import,
cluster access or remediation execution. This extension was not specified in the
initial protocol; results are exploratory software checks, not preregistered efficacy.

| Running pod condition | Expected ready | Upstream result |
|---|---|---|
| Conditions absent | false | true |
| Conditions empty | false | true |
| Initialized only; Ready absent | false | true |
| Ready=True | true | true |
| Ready=False | false | false |
| Deletion timestamp present | false | false |

Three false positives in this isolated predicate. Source:
[check_status.py](https://github.com/LLM4AIOps/MicroRemed/blob/f579d32279188ea9e5843877d3311d8d7b4ea2c3/chaos/check_status.py).
This is not evidence that any published incident was falsely scored: downstream
checks and actual pod states affect outcomes. No upstream patch, issue or message
sent. Do not silently fix a native baseline and report it as the original method.

## Decision and readiness gate

Reuse existing evaluation concepts; no new generic repair benchmark justified.
Any ARIA pilot must score affected-request applicability, operational recovery and
business correctness separately, and test its oracle with missing evidence and
symptom-suppressing changes. This is evaluation design, not demonstrated novelty.

Strong-agent evaluation access remains unresolved. Installed local models are
Gemma 4B/12B and Qwen 8B. No model calls made in cycle 3. Broadening deployments or
implementing a new policy before a capable baseline is available would commit to
an unvalidated design. Pause the campaign at 3/25 pending a user model-access
choice; preserve remaining 22 iterations. No claim that all offline work is
impossible: further local-only preparation is possible, but cannot answer the main
comparative question and requires an explicit decision to continue that track.

Options: provide an approved reproducible strong-agent endpoint/runtime with a
spending ceiling if paid, or choose local-only exploratory development with no
competitive/publication efficacy claims. No credentials requested in chat and none
searched. Next after access: matched ordinary-agent/checklist/policy pilot with
isolated cases, fixed per-case budget and evaluator-only truth. If local-only is
selected, next work is oracle-negative tests and mixed-version capture feasibility,
not a paper-readiness conclusion.
