# ADR-C3-01: reuse the benchmark foundation; narrow the research claim

Status: proposed research direction; accepted no-rewrite decision.
Date: September 28, 2026. Decider: user for new spend or expanded scope.

## Evidence and overlap

This is a bounded audit, not proof of absence across the literature. No native
method was executed during this iteration and no efficacy comparison was run.

| Work | Evidence inspected | Consequence |
|---|---|---|
| [PRAXIS](https://arxiv.org/abs/2512.22113) | Previous source inspection of Zenodo agent, mini-agent and collector; not reproduced | Program/observability traversal is already covered; do not claim new code-aware RCA |
| [EviRCA](https://github.com/yuhao541/EviRCA) | Earlier pipeline/runner/log-view inspection at bc11c06932717751f68b8ed7da6d31f5c23c952c; not reproduced | Extraction/reasoning separation and failures using surfaced evidence overlap directly |
| [RCAFlow](https://ojs.aaai.org/index.php/AAAI/article/view/36991) | Previous paper review; official code not located | Workflow specialization is prior art; code availability unknown, not evidence of absent capability |
| [OpsHarness](https://opsharness.org/) | Official site refreshed; still Code Coming Soon | General-agent harness evolution with verification is prior art; cannot claim native code reproduction |
| [RootCauseBench](https://github.com/edgedelta/root-cause-bench) | Current README plus archived DNS-case grader source, without reading its ground-truth file | Correct culprit SHA gates pass; remediation is an answer label, not an executed repair. Decoys and no-code controls already exist |
| [Cloud-OpsBench](https://github.com/LLM4Ops/Cloud-OpsBench) | Re-read pinned diagnostic-evidence-graph evaluator interface | Evidence sufficiency/milestone dependencies already evaluated; an evidence checklist is not a new contribution |
| [STAR](https://arxiv.org/abs/2605.15581) | Abstract, not native code or full reproduction | Stage audits and counterfactual patch/replay repair RCA reasoning traces. Do not confuse this with application-code repair |
| [R2Act](https://arxiv.org/abs/2607.04623) | Newly identified abstract | Recovery-validity/action-target evaluation and a live-replay protocol already exist. Broad diagnosis-to-safe-action novelty is contradicted; full artifact comparison required next |

Additional leads: [DevOpsBench-100](https://blobfish.ai/benchmarks/devopsbench-100)
search excerpt claims executable end-state invariants; full page fetch failed due
size, so no verified implementation claim. [Sev1-Bench](https://github.com/edgedelta/sev1-bench)
repository opened; not source-audited, not yet eligible for a method comparison.

## Decision

Reject broad novelty claims for multimodal/Git-aware RCA, staged reasoning,
verification, decoy resistance and safe-action scoring. Do not build a replacement
framework or launch more small-model diagnosis batches based on these claims.

Remaining candidate question: under mixed deployed versions and cohort-specific
configuration, does checking the applicability of evidence to the affected request
reduce false change attribution at matched diagnostic coverage and budget? This
is an unconfirmed evaluation gap, not an established original method. R2Act's
action/target semantics must be inspected before asserting a distinction.

Potential falsifiers: nearest method already tests this mechanism under equivalent
conditions; ordinary strong agent/checklist solves the same cases; apparent benefit
comes only from extra evidence, more calls or suppressing all recommendations.

## Repository roles and trade-offs

| Option | Evidence/strength | Cost or limitation | Decision |
|---|---|---|---|
| OTel Demo local b74a7bc7bbe66099c61951f42b24dab8b6f02d18 | Actual prior live fault/capture/recovery foundation | One familiar authored fault, incomplete history/config linkage; not fresh holdout | Keep as development system; no in-place upgrade of archived runs |
| Spring Petclinic Microservices aefaf7fa9eb0ab911a24c346ca0e4dc5837251c7 | Remote pom/compose/README/LICENSE inspected: Boot 4.0.1, Java 17, Cloud 2025.1.0, Apache-2.0, Zipkin/Prometheus | No local build tested; default compose has mutable image tags and GenAI service credential variables | Conditional second stack; pin source-built images and exclude GenAI dependency safely before deployment |
| Train Ticket local 313886e99befb94be6cd45f085c98e0019f59829 | Existing clean checkout and richer service surface | Runtime and collection not revalidated | Reserve; no new deployment justified now |
| Online Boutique local 34ffea9175946982c3088ed84994fe6019ad6e92 | Existing clean checkout | Shared lineage with OTel does not demonstrate independent generalization | Do not call it independent replication by default |

Petclinic source links at the audited pin:
[pom](https://github.com/spring-petclinic/spring-petclinic-microservices/blob/aefaf7fa9eb0ab911a24c346ca0e4dc5837251c7/pom.xml),
[compose](https://github.com/spring-petclinic/spring-petclinic-microservices/blob/aefaf7fa9eb0ab911a24c346ca0e4dc5837251c7/docker-compose.yml).
No synthetic numerical fit score: missing build data cannot justify precise ranks.

## Runtime and implementation boundary

Ollama list: gemma3:4b, gemma3:12b, qwen3:8b; no loaded models. Process-name audit
found no active pytest/experiment/Colima command (not a complete VM health check).
No new local inference calls. These models support development, but their earlier
failures are not a strong-agent baseline. Hosted access/spend remains unauthorized.

Existing `collect_deployed_changes` already binds explicit full Git revisions and
incident cutoff, marks deployment association as noncausal and unauthenticated.
It does not connect affected request instance/cohort to deployed revision. Reuse it
if the narrower question survives; do not rewrite the collector.

## Outcome and next action

Iteration 2 completed: broad novelty rejected, narrower question provisional,
OTel retained, Petclinic constrained rather than blindly deployed. No model efficacy
test. Architecture and Testing Strategy skills influenced explicit trade-offs and
separation of software checks from agent benefit.

Next iteration: inspect R2Act full method/action schema and available artifacts,
then decide whether to reuse that evaluation or whether the proposed distinction
requires a separate pilot. No irreversible infrastructure work before this gate.
