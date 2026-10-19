# ARIA: primary-source literature review and research reset

Review date: 26 September 2026. This is a targeted, source-verified scoping review,
not an exhaustive systematic review or a claim of research priority. No model
experiments, dependency installations, production access or changes to frozen
results were performed. The bounded experiment ledger remains 18/25 and paused.

## 1. Decision

Build and evaluate an evidence-driven incident investigator, not another generic
multimodal/multi-agent RCA wrapper. Reuse existing benchmark interfaces and methods.
The potentially useful research question is narrower:

> Can incident-time provenance and explicit evidence requirements reduce unsupported
> deployed-change attribution and unsafe mitigation recommendations, without merely
> increasing abstention or withholding difficult cases?

This is a candidate question, **not established novelty**. Service-to-code reasoning,
specialist agents, evidence extraction, and process evaluation already have close
precedents. PR/requirement context and feature flags alone do not establish novelty.
The proposed contribution must survive comparisons and a renewed overlap check.

The strongest immediate change is methodological: separate evidence availability,
retrieval, interpretation, attribution, and mitigation evaluation. A valid hash or
citation is not proof of a causal claim. A passing software suite is not RCA accuracy.

## 2. Review method and limits

Search families: LLM RCA and microservices; telemetry plus code/deployment context;
evidence extraction versus reasoning; multi-agent investigation; propagation-aware
benchmarks; requirement/PR context; feature-flag rollback and business correctness.
Followed references from EviRCA and PRAXIS and inspected official repositories.

Inclusion: original papers, author-hosted manuscripts, official venue records,
author project repositories and vendor-owned documentation for product overlap.
Secondary summaries and search snippets were discovery aids only. Distinguish
published work, accepted manuscripts, preprints and living software documentation.
Reported scores are author claims under their protocols, not reproduced ARIA results.
No cross-paper leaderboard comparison is valid without aligned inputs and scoring.

Limitations: no exhaustive citation database export/PRISMA screening count; some
artifacts remain inaccessible or incomplete; code redistribution terms need checking;
private industrial evaluations cannot necessarily be reproduced. The absence of a
matching paper in this bounded search is not evidence that no such paper exists.

## 3. Closest methodological prior art

| Work and verified status | Relevant contribution already present | Implication for ARIA |
|---|---|---|
| [RCACopilot](https://tianyin.github.io/pub/rca-copilot.pdf), EuroSys2024 | Alert-specific collection of heterogeneous diagnostic information and LLM root-cause categorization/explanation | Evidence collection plus an LLM is not novel; category accuracy is not causal-commit accuracy. |
| [RCAgent](https://arxiv.org/html/2310.16340v3), CIKM2024 | Autonomous controller, code/log expert tools, context management and trajectory aggregation | Specialist decomposition and code browsing already exist; industrial evaluation is not an interchangeable public benchmark. |
| [COCA](https://conf.researchr.org/details/icse-2025/icse-2025-research-track/223/COCA-Generative-Root-Cause-Analysis-for-Distributed-Systems-with-Code-Knowledge), ICSE2025 | Connects runtime symptoms to source knowledge and execution paths for generative RCA | Source-aware RCA is established. [Repository](https://github.com/YichenLi00/COCA) currently exposes only a README; exact reproduction is not established. |
| [Between Promise and Pain](https://alessandrocornacchia.github.io/assets/pdf/apsys25-llm-failure-analysis-cornacchia.pdf), APSys2025 | Studies code/document retrieval and summarized/expert telemetry tools; reports agent failure modes | More context is not automatically better. Replicate practical matched-access baselines instead of assuming docs or agents help. |
| [PRAXIS](https://arxiv.org/html/2512.22113v3), v3 April2026; metadata identifies DSN2026 acceptance and linked IEEE DOI | Traverses service and program dependencies; distinguishes primary failures from symptoms; reports code/configuration origins and propagation | Closest architectural neighbor. Audit its [released artifact](https://doi.org/10.5281/zenodo.19163486) before rebuilding graph-guided investigation. Artifact execution was not verified here. |
| [RCAFlow](https://ojs.aaai.org/index.php/AAAI/article/view/36991), AAAI2026 | Workflow-informed hierarchical multi-agent planning from operational documents | Runbook-guided agent orchestration is not a standalone contribution. |
| [EviRCA](https://arxiv.org/html/2609.19825v1), September2026 preprint | Deterministic multimodal evidence extraction separated from read-only LLM reasoning | Evidence-first design itself is already claimed. Compare against it where contracts align; do not rebrand the mechanism. |

EviRCA's documented limitations include incomplete evidence coverage and inherited
closed candidate/reason sets and known fault counts. Its [implementation](https://github.com/yuhao541/EviRCA)
is available, but our existing [source audit](../experiments/evirca-reproduction-readiness-2026-09-22.md)
found whole-day baseline access and no license file at the inspected revision.
Native reproduction must preserve its protocol; a prospective pre-cutoff adaptation
must be named separately. Do not label temporal access differences as misconduct.

PRAXIS v3 describes30 injected live-Kubernetes scenarios integrated into ITBench.
It is a useful code/propagation comparator, not proof that deployed-change intent
and flag safety have been solved. Avoid comparing our tiny4B pilot score directly
with its reported performance under different models, budgets and environments.

## 4. Benchmarks: fit to the actual research question

| Source | What primary material establishes | Proposed role and unresolved gate |
|---|---|---|
| [Cloud-OpsBench](https://github.com/LLM4Ops/Cloud-OpsBench) | Current repository reports754 cases across Online Boutique/Train-Ticket,57 fault types, snapshot tools, process milestones, and98 application-code cases. Code files are available for Boutique, not all cases. | First candidate for scalable offline diagnosis/process evaluation. Audit label-bearing metadata, directory names, tool cache, source completeness and native scorer before adoption. Repository release, not a verified paper venue here. |
| [AgenticOpsEval](https://www.aiops.cn/gitlab/aiops-live-benchmark/agenticopseval/-/raw/main/README.md), [June2026 preprint](https://arxiv.org/abs/2606.29193) | Reports503 cases:400 AIOps2025 and103 RCA100; includes key-evidence or causal-chain labels and telemetry | Second-system/process-grounding replication candidate. Labels and answer-key directories must be evaluator-only; data access/licenses and deduplication remain to audit. |
| [OpenRCA](https://github.com/microsoft/OpenRCA), ICLR2025 project | Enterprise telemetry tasks with native scorer and RCA-agent | Appropriate native comparison for EviRCA; not evidence of PR/flag mitigation correctness. Upstream recommends substantial memory/storage; budget before adoption. |
| [RCAEval](https://arxiv.org/abs/2412.17015), WWW Companion2025 |735 failure cases from three systems; multimodal telemetry and reproducible RCA baselines | Retain existing frozen400-incident study. Useful service/fault localization track, not a complete deployed-change/intent benchmark. |
| [RootCauseBench](https://github.com/edgedelta/root-cause-bench), living author/vendor benchmark | Commit-focused incident diagnosis with telemetry/change context | Retain audited36-case pinned version as attribution stress tests. Cases001–006 are development-exposed; current upstream has changed. Never silently replace our pin. |
| [Propagation-aware benchmark](https://arxiv.org/abs/2510.04711), [author project](https://operationspai.github.io/revisiting-rca-evaluation/) | Challenges simple/localized faults; provides propagation-aware generation and reproduction resources | Useful harder generalization track; prior ARIA archive audit is not an inference result. Verify exact release and data contracts before scheduling another large download. |
| [AIOpsLab](https://github.com/microsoft/AIOpsLab) | Live environment, workload/fault orchestration and agent interface | Reuse for controlled lab interventions where feasible, not as an excuse to rebuild orchestration. Needs stable execution resources. |
| [ITBench](https://research.ibm.com/publications/itbench-evaluating-ai-agents-across-diverse-real-world-it-automation-tasks), ICML2025; [repository](https://github.com/itbench-hub/ITBench) | IT automation scenarios, reference agents and execution/evaluation infrastructure | Alternative live harness and home of PRAXIS-associated scenarios; pin one path after feasibility audit. Initial paper scenario counts differ from evolving releases. |

No inspected benchmark has been verified to provide every required link from
incident-time requirement/PR through deployment and cohort flag assignment to
business-safe mitigation ground truth. Therefore use two explicitly separate tracks:
external diagnostic generalization, plus controlled full-evidence mitigation tests.
Do not fabricate PRs for external incidents and imply they are native evidence.

## 5. Product overlap is also real

[Azure SRE Agent's official hub](https://github.com/microsoft/sre-agent) documents
code context, operational integrations and agent customization. This establishes
engineering overlap, not peer-reviewed comparative efficacy.
[LaunchDarkly guarded-rollout documentation](https://launchdarkly.com/docs/home/releases/managing-guarded-rollouts)
already covers regression monitoring and rollback workflows; it also warns about
dependent flags when reverting prerequisites. Simply recommending a flag toggle is
not a new research contribution. ARIA must evaluate whether the flag controls the
affected path and whether fallback preserves the relevant business invariants.

## 6. Reuse decisions

1. Reuse a published benchmark's native tools/scorer first; provide a matched-access
   baseline alongside ARIA. Keep native and adapted scores separate.
2. Audit PRAXIS artifact feasibility, EviRCA licensing/dependencies and Cloud-OpsBench
   scorer/label separation. A citation is not permission to redistribute source.
3. Reuse our verified evidence boundary, deployed-revision lookup, architecture
   contract, frozen prediction barrier and artifact hashing. Integrate them rather
   than rewriting all of ARIA.
4. Use supplied service inventory/registry and deployed code provenance. Do not
   invent a topology construction contribution. Treat declared and observed edges
   as different evidence; stale/incomplete maps must remain visible.
5. Keep a single controller as the main implementation baseline. Add specialist
   agents only as a controlled architecture comparison after evidence contracts work.
6. Exclude legacy auto-remediation heuristics from the new read-only path. No traffic
   is not evidence that a feature flag is off or safe to enable.

## 7. What is and is not currently defensible

**Not defensible novelty:** multimodal RCA, LLM+logs, code-aware RCA, evidence cards,
topology traversal, multiple specialist agents, context retrieval, or flag rollback
alone. The review contains direct prior-art overlap for these building blocks.

**Candidate contribution to test:** an incident-time evidence contract and
verification policy for deployed-change attribution, evaluated with innocent
changes, latent bugs, flag cohorts, stale/misleading intent and business-harming
mitigation decoys. Release reproducible negative controls and independent scoring.

Possible publishable outcomes include a carefully replicated limitation study or
a reliable evidence-validation method. No positive result, novelty, venue acceptance
or deadline is guaranteed. A systems/software-engineering framing is more natural
than an NLP claim unless model reasoning generalization itself becomes central.

## 8. Source pins observed in this review

GitHub API default-branch HEADs checked read-only on review date; these are future
audit pointers, **not imported dependencies or replacements for frozen experiments**.

| Repository | Observed commit |
|---|---|
| Cloud-OpsBench | `d79f1526a4c3315004c09457fbec588eb257dd1c` |
| OpenRCA | `c1bd4af7f635171a1c31cdd567c07d698dff6abc` |
| EviRCA | `bc11c06932717751f68b8ed7da6d31f5c23c952c` |
| AIOpsLab | `ccf08d0d1d5fa5b30f120e2e8549662d44411b35` |
| ITBench | `aa29453e2f139237a69b695f3af2c60fc45e77f6` |
| RootCauseBench | `c2f9b4aae67b092803c7c7d85e3e27facb528f0f` |
| COCA | `692166c80f170c78a8de5aec37d7ad28c54fd873` |

RootCauseBench's existing experimental pin remains
`7e91ecdde0cb682673254dbaef2ed726f4808b18`. Changing upstream must trigger a new
versioned audit, never retroactive score updates. ITBench-Lite retrieval was not
reliably available in this review; do not make it a committed dependency yet.

## 9. Follow-through

The concrete workflow, hypotheses, acceptance tests, statistics and sequencing are
in [the scientific implementation/evaluation plan](2026-09-26-scientific-plan.md).
This review does not restart the paused automation. Before any novelty statement
in a manuscript, refresh the closest-neighbor search, particularly PRAXIS,
EviRCA, RCAFlow and process-grounding benchmarks, and record new overlap explicitly.
