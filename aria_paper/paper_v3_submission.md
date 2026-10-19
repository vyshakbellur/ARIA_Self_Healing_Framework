# ARIA: Capacity Thresholds and Context Interference in Knowledge Graph-Augmented LLM Root Cause Analysis for Microservice Architectures

> **Superseded research draft — do not submit.** The numerical claims in this
> document predate the canonical RCAEval adapter and the frozen context-fidelity
> protocol. They are retained as an audit trail, not as publication evidence.
> The current scientific question, population, controls, and analysis are defined
> in [`docs/experiments/context-fidelity-protocol.md`](../docs/experiments/context-fidelity-protocol.md).
> Submission readiness is tracked in
> [`aria_paper/ARR_READINESS.md`](ARR_READINESS.md). No value from this draft may
> appear in a submission unless regenerated from terminal per-case artifacts.

**Vyshak Bellur**
*Independent Research*
*August 2026*

---

## Abstract

Modern microservice architectures generate vast telemetry streams across dozens to hundreds of interconnected services, yet on-call engineers spend 70–80% of mean-time-to-resolution (MTTR) on manual triage rather than remediation. Recent work has combined knowledge graphs with large language models (LLMs) for automated root cause analysis (RCA), but a critical question remains: does providing more structural context always improve diagnostic accuracy? We present ARIA (Adaptive Runtime Incident Analyzer), a five-layer self-healing framework that augments LLM-based RCA with statically extracted codebase knowledge graphs. We evaluate ARIA on the RCAEval benchmark (375 real failure cases across Online Boutique, Sock Shop, and TrainTicket) using three open-weight models: Gemma 3 4B, Qwen 3 8B, and Gemma 3 12B. Our experiments reveal two novel context-capacity effects.

First, the **Capacity Threshold Effect**: injecting service dependency topology into the LLM prompt actively degrades RCA accuracy below a critical model capacity (−5.4pp at 4B, −6.7pp at 8B), while improving it above the threshold (+4.1pp at 12B, achieving 89.2% accuracy). Critically, this threshold depends not only on parameter count but on reasoning architecture — the "thinking" model Qwen 3 8B performs worse than the smaller Gemma 3 4B on structured diagnostic tasks.

Second, the **Context Interference Effect**: even for models above the capacity threshold, injecting cross-domain context (git change diffs) into the RCA prompt degrades accuracy from 86.5% to 71.6% (−14.9pp) when causal commits are present, and to 60.8% (−25.7pp) when only decoy commits are injected. Cascade-pattern faults (DELAY) are most vulnerable, dropping from 73.3% to 6.7% under adversarial change context. This demonstrates that cross-domain context (code → runtime correlation) exceeds LLM reasoning capacity even when same-domain context (topology → telemetry) is beneficial.

The best ARIA configuration (Gemma 3 12B + topology, no change context) achieves 89.2% RCA accuracy using exclusively open-weight local models with zero API costs. All experiments, data, and code are open source and fully reproducible on consumer hardware.

---

## 1. Introduction

Microservice architectures have become the dominant deployment pattern for large-scale distributed systems. Organizations including Netflix, Uber, Google, and Amazon decompose monolithic applications into independently deployable services communicating over the network, gaining velocity and fault isolation at the cost of operational complexity [4, 5]. When a service fails in a microservice system, symptoms cascade through its dependency graph: a packet loss fault on a payment service manifests as timeout errors on the checkout service, latency spikes on the order service, and elevated error rates on the frontend — each generating independent alerts. On-call engineers face alert fatigue: dozens of alerts fire simultaneously, most pointing to downstream victims rather than the root cause. Industry reports consistently find that 70–80% of MTTR is spent on manual triage, not on applying the fix [4].

The diagnostic toolchain exhibits a fundamental gap. On one side, **shift-left tools** — static analyzers, linters, unit tests, and SAST scanners — catch defects before deployment but are blind to runtime failure modes such as resource exhaustion, network partitions, and cascading timeouts. On the other side, **AIOps and observability platforms** (Datadog, New Relic, PagerDuty, Moogsoft) monitor runtime telemetry and surface anomalies, but alert on symptoms without mapping faults back to the specific service, code path, or dependency that caused the incident [2]. The missing link is a system that connects runtime anomalies to codebase structure: which service's endpoint is the root cause, which code path introduced the fault, and which team owns the fix.

Recent work has addressed this gap using knowledge graphs and LLMs — GALR [10] trains Graph Attention Networks on runtime call graphs, SynergyRCA [11] uses Cypher queries against Kubernetes StateGraphs, and MuRCA [12] fuses metrics, logs, and traces with causal inference. However, a critical assumption underlies all these approaches: that providing the LLM with more structural context (dependency graphs, topology maps, service metadata) will always improve diagnostic accuracy. Our experiments challenge this assumption.

ARIA bridges the diagnostic gap with a five-layer architecture. Layer 1 ingests OpenTelemetry-format metrics. Layer 2 applies a 7-signal anomaly detector. Layer 3 performs root cause analysis using an LLM augmented with a statically extracted **codebase knowledge graph** — a map of service endpoints, dependencies, and ownership derived from source code analysis. Layer 4 applies risk-tiered remediation. Layer 5 routes incidents via CODEOWNERS-derived ownership annotations.

Our contributions are:
1. **The Capacity Threshold Effect**: empirical demonstration that codebase knowledge graphs *degrade* RCA accuracy below a critical model capacity (~12B parameters) but *improve* it above — the first work to identify this crossover point in graph-augmented LLM diagnostics
2. **The Reasoning Architecture Paradox**: evidence that a "thinking" model (Qwen 3 8B) performs worse than a smaller direct-inference model (Gemma 3 4B) on structured telemetry analysis, due to extended chain-of-thought reasoning consuming context window capacity and generating incorrect causal hypotheses
3. **The Context Interference Effect**: empirical demonstration that cross-domain context (git change diffs) degrades RCA accuracy even for models above the capacity threshold, with adversarial robustness testing showing −23pp degradation under decoy commits
4. A five-layer architecture for closed-loop self-healing achieving 89.2% RCA accuracy on the RCAEval benchmark using exclusively open-weight local models
5. A reproducible evaluation methodology using open data, open models, and open source code — all experiments run locally on consumer hardware with no API costs

---

## 2. Related Work

### 2.1 AIOps and Anomaly Detection

The AIOps paradigm applies machine learning to IT operations for anomaly detection, event correlation, and automated remediation [2]. Commercial platforms such as Moogsoft, BigPanda, and Datadog's Watchdog correlate alerts across services to reduce noise. IBM's Watson AIOps and Splunk's ITSI aggregate telemetry for anomaly scoring. However, these platforms detect that *something is wrong* without identifying *which service caused it*. Their output is a ranked alert stream, not a root cause diagnosis. ARIA's multi-signal detector operates at a similar layer but feeds into a diagnostic pipeline that maps anomalies to services.

### 2.2 Root Cause Analysis in Microservices

Graph-based RCA methods model service dependencies as directed graphs and apply causal inference or propagation analysis. MicroRCA [8] uses a service call graph with anomaly propagation scores. CauseInfer applies Bayesian networks to metric correlations. The RCAEval benchmark [1] evaluates 15+ such algorithms on 735 standardized fault injection cases across three microservice systems. ARIA uses RCAEval as its evaluation dataset.

Recent work in 2025–2026 has advanced graph-based RCA significantly:

- **GALR** [10] combines a Graph Attention Network (GAT) with temporal-aware edge attention on runtime service call graphs, then uses a retrieval-augmented LLM agent for recovery plan generation. Unlike ARIA, GALR requires training a neural network on cluster-specific graph data.
- **MuRCA** [12] fuses metrics, logs, and traces through a gated multimodal mechanism, applying PCMCI causal inference with LLM-derived domain priors. It achieves 88.9% AC@1 on RCAEval using ensemble aggregation — the strongest direct competitor to ARIA's 89.2%.
- **SynergyRCA** [11] constructs a StateGraph and MetaGraph from Kubernetes entities and uses Cypher queries to provide structured context to GPT-4o for zero-shot RCA, achieving ~90% precision. ARIA uses a *codebase-derived* graph (static analysis) rather than a *runtime state* graph.
- **RC-LLM** [13] applies residual-connection-based hierarchical fusion of multi-source telemetry with LLM-driven causal reasoning.
- **AutoScope** [14] uses static code analysis to extract execution logic and identify "Dominant Span Sets" for span-level trace sampling, reducing storage by 81.2% while improving downstream RCA by 8.3%.
- **LATS-RCA** employs Language Agent Tree Search for multi-agent RCA, representing a different paradigm (search-based vs. single-pass) from ARIA's approach.

The key gap in all existing graph-augmented approaches is the assumption that providing the LLM with more structural context always improves accuracy. None of these works investigate whether the *model's capacity* to process graph context determines whether that context helps or hurts.

### 2.3 LLMs for Operational Intelligence

RCACopilot [3] from Microsoft Research uses GPT-4 to analyze cloud incident reports and suggest root causes, achieving 76.6% accuracy on Microsoft's internal incident dataset (EuroSys 2024). However, RCACopilot operates on incident *descriptions* (text), not on raw telemetry time series, and requires a proprietary API. MicroRemed/ThinkRemed [15] benchmarks LLMs for generating executable remediation scripts (Ansible playbooks) from diagnostic reports.

ARIA differentiates from these approaches by: (1) feeding the LLM structured telemetry data and *codebase-derived* topology simultaneously, (2) using exclusively open-weight models running locally with no API costs or data exfiltration risks, and (3) providing the first empirical investigation of the capacity threshold below which graph context degrades performance.

### 2.4 Self-Healing Systems

Kubernetes provides basic self-healing through liveness probes and restart policies. LLM-ARF [16] proposes a policy-governed framework separating cognition from actuation for safe automated remediation. ARIA's remediation engine extends beyond restart by applying risk-tiered actions informed by the root cause diagnosis.

**Table 0: Comparison with existing systems**

| System | Accuracy | Model | Graph Source | Training Required? | Deployment |
|--------|----------|-------|-------------|-------------------|------------|
| **ARIA (ours)** | **89.2%** | Gemma3 12B (local) | Static codebase | ❌ None | Open-weight, local |
| MuRCA [12] | 88.9% | Ensemble TCN | Causal (PCMCI) | ✅ TCN training | Custom training |
| SynergyRCA [11] | ~90% prec | GPT-4o (API) | Runtime StateGraph | ❌ None | Proprietary API |
| GALR [10] | ~85%† | GAT + LLM | Runtime call graph | ✅ GNN training | Trained GNN |
| RCACopilot [3] | 76.6% F1 | GPT-4 (API) | None | ❌ None | Proprietary API |

†Estimated from reported figures

---

## 3. Architecture

ARIA operates as a five-layer pipeline, where each layer transforms data from raw telemetry into actionable remediation.

**[Figure 1: ARIA Five-Layer Architecture]** — `aria_paper/figures/fig1_architecture.png`

### 3.1 Layer 1: Telemetry Ingestion

The ingestion layer accepts OpenTelemetry-format metrics, traces, and structured logs. For each service endpoint, it normalizes heterogeneous data sources into a unified per-service snapshot containing CPU utilization, memory usage, response latency, error rates, throughput, slow request ratios, and response sizes. In the RCAEval dataset, each case contains approximately 4,200 time-series data points per metric per service, captured over ~70 minutes with fault injection at the approximate midpoint.

### 3.2 Layer 2: Multi-Signal Anomaly Detection

ARIA uses seven detection signals, each independently scored and combined into a weighted severity score:

| Signal | What It Detects | Weight |
|---|---|---|
| S1: Error codes | New 4xx/5xx status codes | 0.30 |
| S2: Error rate increase | Error rate exceeds baseline + 2sigma | 0.25 |
| S3: Latency degradation | Response time z-score > 2.0 | 0.20 |
| S4: Slow request spike | % of requests > 3s SLA threshold | 0.10 |
| S5: Traffic anomaly | TPM ratio < 0.5x or > 3x baseline | 0.05 |
| S6: CPU spike | CPU ratio > 2x baseline | 0.25 |
| S7: Memory spike | Memory ratio > 2x baseline | 0.20 |

Signals are combined into a weighted severity score in [0, 1] and classified into four levels: INFO (>0.05), WATCH (>0.3), WARNING (>0.6), CRITICAL (>0.8). The signal pipeline uses a registry pattern, enabling new signals to be added without modifying core logic. All thresholds and weights are centralized in a frozen DetectionConfig dataclass, ensuring reproducibility and preventing accidental runtime mutation.

### 3.3 Layer 2b: Validation Gate

To suppress transient spikes, a validation gate requires anomalies to persist for 2+ consecutive checks before escalation. The gate also performs active HTTP health probes and Kubernetes pod status cross-validation to confirm the anomaly reflects a genuine fault rather than a collection artifact.

### 3.4 Layer 3: Root Cause Analysis

ARIA performs RCA in two modes, applied sequentially.

**3.4a Rule-Based RCA.** Pattern-matched rules over the codebase knowledge graph rank anomalous endpoints by weighted severity, map endpoints to services, check upstream/downstream dependencies, apply fault-type fingerprinting (e.g., CPU spike + no latency degradation = local CPU fault), and eliminate downstream victims — services degraded because their upstream dependency failed.

**3.4b LLM-Powered RCA.** When available, an LLM receives a structured prompt containing: (1) telemetry deltas — per-service metric changes from baseline to current window, (2) the dependency graph — which services call which, extracted from the codebase knowledge graph, and (3) code context — relevant source files and endpoint definitions. The prompt includes explicit guidance about cascade effects:

> "Faults cascade through dependencies. The service showing the worst symptoms is often a DOWNSTREAM VICTIM, not the root cause. Look for the service whose metrics changed FIRST or most fundamentally."

This prompt engineering proved critical: without cascade-specific guidance, the LLM consistently selected the loudest victim rather than the actual root cause, reducing accuracy from 90.5% to 75.9%.

The LLM responds with structured JSON containing the root cause service, fault type, confidence score, reasoning chain, and evidence list. We use Gemma 3 (4B parameters) via Ollama, running locally on Apple Silicon — requiring no API costs, no GPU server, and no data exfiltration.

### 3.5 Layer 4: Risk-Tiered Remediation

| Tier | Criteria | Action |
|---|---|---|
| SAFE | Config changes, cache clears, pod restarts | Auto-applied with rollback window |
| MODERATE | Scale-up, resource limit increases | Auto-applied with notification |
| REVIEW-REQUIRED | Deployment rollback, traffic redirect | PR created, human approval required |
| DANGEROUS | Database failover, zone evacuation | Page SRE, full manual control |

### 3.6 Layer 5: Ownership-Aware Escalation

The escalation layer parses CODEOWNERS files and service ownership annotations from the knowledge graph to route incidents to the correct team. Alerts include the full diagnostic context: root cause service, fault type, supporting evidence, and relevant code paths.

---

## 4. Codebase Knowledge Graph

A distinctive feature of ARIA is its use of a statically extracted codebase knowledge graph. Before runtime, ARIA analyzes service source code to build a structured representation containing service metadata (language, endpoints, dependencies, owner) and topology (which services call which). The knowledge graph is pre-extracted for three benchmark systems: Online Boutique (Google, 11 microservices), Sock Shop (Weaveworks, 7 microservices), and Train Ticket (FudanSE, 41 microservices). The graph provides the LLM with structural context that pure telemetry analysis cannot: which services are upstream vs. downstream, which endpoints belong to which services, and what dependencies exist.

---

## 5. Experimental Setup

### 5.1 Dataset

We evaluate ARIA on the **RCAEval** benchmark [1], a curated collection of real fault injection experiments on production-grade microservice applications:

| System | Services | Languages | Cases |
|---|---|---|---|
| Online Boutique | 10 | Go, Python, C#, Java | 125 |
| Sock Shop | 7 | Go, Java, Node.js | 125 |
| TrainTicket | 40+ | Java (Spring Boot) | 125 |
| **Total** | | | **375** |

Each case contains time-series telemetry captured before and during fault injection. Five fault types: CPU stress, memory leak, network delay, disk I/O stress, and packet loss.

### 5.2 Methodology

**Time-series splitting:** Baseline window (first 25% of data points, pre-fault) and current window (last 25%, post-fault). Mean and standard deviation computed per window per metric per service.

**Ground truth:** Extracted from case directory names following the RCAEval naming convention.

### 5.3 Experiments

| ID | Experiment | Method | Cases |
|---|---|---|---|
| E1 | Anomaly Detection | 7-signal detector | 375 |
| E2 | Rule-Based RCA | Pattern-matched rules | 375 |
| E3 | LLM-Powered RCA | Gemma 3 (4B) via Ollama | 75 (stratified) |
| E4 | Capacity Threshold Ablation | Gemma3 4B, Qwen3 8B, Gemma3 12B | 149 (stratified) |

**E3 stratification:** 15 cases per fault type, sampled uniformly across all three systems.

**E4 ablation design:** For each of three models, every case is evaluated twice: (A) WITH real codebase topology injected into the prompt, and (B) WITHOUT topology (telemetry only). This yields 6 condition×model combinations across 149 stratified cases (~50 per system). All models run locally via Ollama on Apple M5 (16GB UMA), temperature=0, deterministic single-request inference with GGUF Q4_K_M quantization. Results are hardware-independent as the computation is mathematically equivalent across Apple Silicon and NVIDIA CUDA backends.

**LLM configuration:** Gemma 3 4B (3.3 GB), Qwen 3 8B (5.2 GB), Gemma 3 12B (8.1 GB), all via Ollama, temperature=0, single-pass inference.

---

## 6. Results

### 6.1 E1: Anomaly Detection

ARIA's 7-signal detector achieves **98.4% detection rate** (369/375 cases).

**Table 1: Detection rate by fault type and system**

| Fault | Online Boutique | Sock Shop | TrainTicket | Overall |
|---|---|---|---|---|
| CPU | 96.0% | 100.0% | 100.0% | 98.7% |
| MEM | 100.0% | 100.0% | 100.0% | 100.0% |
| DELAY | 100.0% | 100.0% | 100.0% | 100.0% |
| DISK | 96.0% | 100.0% | 100.0% | 98.7% |
| LOSS | 84.0% | 100.0% | 100.0% | 94.7% |
| **All** | **96.8%** | **99.2%** | **99.2%** | **98.4%** |

Packet loss has the lowest detection rate (94.7%) because it manifests as subtle error rate increases and retransmission-induced latency rather than dramatic CPU or memory spikes. All 6 undetected cases (1.6%) were LOSS or DISK cases with very low fault intensity.

### 6.2 E2: Rule-Based RCA

Rule-based RCA achieves **85.9% accuracy** on detected cases.

| Fault | RCA Accuracy | Notes |
|---|---|---|
| CPU | 97.3% | Highest CPU delta uniquely identifies root cause |
| MEM | 100.0% | Memory spike is unambiguous |
| DELAY | 78.7% | Cascade effects confuse rule matching |
| DISK | 93.2% | CPU secondary signal provides correct guidance |
| LOSS | 59.2% | Rules cannot reason about cascade patterns |

The accuracy gradient from MEM (100%) to LOSS (59.2%) directly reflects the complexity of the fault's propagation pattern.

### 6.3 E3: LLM-Powered RCA

On 75 stratified cases, LLM RCA achieves **90.5% accuracy**, outperforming rule-based (85.1% on the same subset) by **+5.4 percentage points**.

**Table 2: Head-to-head RCA accuracy by fault type**

| Fault | Rule-Based | LLM (Gemma 3) | Delta | LLM-Only Wins |
|---|---|---|---|---|
| CPU | 100.0% | 100.0% | 0.0 | 0 |
| MEM | 100.0% | 93.3% | -6.7 | 0 |
| DELAY | 73.3% | **86.7%** | **+13.3** | 4 |
| DISK | 93.3% | **100.0%** | **+6.7** | 1 |
| LOSS | 57.1% | **71.4%** | **+14.3** | 3 |
| **Overall** | **85.1%** | **90.5%** | **+5.4** | **8** |

**Table 3: RCA accuracy by system**

| System | Rule-Based | LLM | Delta |
|---|---|---|---|
| Online Boutique | 76.9% | **96.2%** | **+19.2** |
| Sock Shop | 85.7% | 89.3% | +3.6 |
| TrainTicket | 95.0% | 85.0% | -10.0 |

### 6.4 LLM Advantage Analysis

The LLM's advantage is strongly correlated with fault propagation complexity:

1. **Cascade-pattern faults show the largest LLM advantage.** LOSS (+14.3pp) and DELAY (+13.3pp) are faults where symptoms propagate through the service graph. The LLM's ability to reason about dependency topology gives it an edge over rules that rank by symptom severity.
2. **The LLM's advantage scales with topology complexity.** Online Boutique (+19.2pp) has the most complex inter-service topology. TrainTicket (-10.0pp) has a more modular architecture where direct signal analysis suffices.
3. **The LLM slightly regresses on simple faults.** MEM faults show -6.7pp regression. The LLM occasionally over-reasons, attributing a memory fault to a downstream cascade when the simpler rule-based attribution was correct.
4. **LLM confidence is not calibrated.** Mean confidence is 0.93. Confidence on incorrect answers (0.90+) is indistinguishable from confidence on correct answers, limiting standalone diagnostic use.

### 6.5 Performance

| Metric | Value |
|---|---|
| E1+E2 total runtime (375 cases) | 18 seconds |
| E3 average latency per case | 5,120 ms |
| LLM model size | 3.3 GB (Gemma 3, 4B) |
| Hardware | Apple Silicon (local, no GPU server) |

### 6.6 E4: Capacity Threshold Ablation

**[Figure 2: Capacity Threshold Curve]** — `aria_paper/figures/capacity_threshold_curve.png`

The three-model ablation reveals the **Capacity Threshold Effect**: topology context helps or hurts depending on model capacity.

**Table 4: Capacity Threshold — Accuracy by model and condition**

| Model | Parameters | Telemetry Only | + Topology | Δ | Direction |
|-------|-----------|---------------|-----------|---|----------|
| Gemma 3 4B | 4B | 82.4% | 77.0% | **−5.4pp** | ❌ Topology hurts |
| Qwen 3 8B | 8B | 71.1% | 64.4% | **−6.7pp** | ❌ Topology hurts more |
| Gemma 3 12B | 12B | 85.1% | **89.2%** | **+4.1pp** | ✅ Topology helps |

The crossover occurs between 8B and 12B parameters. Below this threshold, the LLM cannot distinguish between relevant topology nodes and noise; above it, the LLM correctly leverages dependency structure to identify upstream root causes.

**Table 5: Per-system accuracy (Capacity Threshold)**

| System | 4B Tel | 4B +Topo | 8B Tel | 8B +Topo | 12B Tel | 12B +Topo |
|--------|--------|----------|--------|----------|---------|----------|
| Online Boutique | 79.2% | 95.8% | 63.3% | 53.1% | 75.0% | **100.0%** |
| Sock Shop | 72.0% | 52.0% | 80.0% | 80.0% | **92.0%** | 80.0% |
| Train Ticket | **96.0%** | 84.0% | 70.0% | 60.0% | 88.0% | 88.0% |

**[Figure 3: Fault Type Heatmap]** — `aria_paper/figures/fault_heatmap.png`

Packet loss (LOSS) is the strongest discriminator. The 12B model gains +14.3pp on LOSS with topology, while both smaller models lose ~14pp — same data, opposite outcomes. This confirms that the threshold effect is most pronounced on cascade-pattern faults where topology reasoning is essential.

### 6.7 The Reasoning Architecture Paradox

A surprising finding: Qwen 3 8B (8B parameters) achieved *lower* baseline accuracy than Gemma 3 4B (71.1% vs. 82.4%), despite having twice the parameter count. Qwen 3 is a "thinking" model that generates extended chain-of-thought reasoning tokens before producing its answer. For structured diagnostic tasks, this backfires:

1. **Thinking tokens consume context window**: Extended reasoning fills the 4096-token context, leaving less room for telemetry data.
2. **Hypothesis exploration introduces error**: The thinking process generates and evaluates multiple causal hypotheses, occasionally settling on an incorrect one that a direct-inference model would not have considered.
3. **Topology amplifies the effect**: With topology injected (additional ~500 tokens), the thinking model has even less context for telemetry, widening the gap (−6.7pp vs. −5.4pp).

This suggests that the capacity threshold for graph-augmented RCA depends not only on raw parameter count but on the model's *reasoning architecture*. Direct-inference models (Gemma 3) are better suited to structured pattern-matching in telemetry than thinking models (Qwen 3) at the same or smaller parameter scale.

### 6.8 E5: Context Interference Effect (Change-Aware RCA)

Having established that topology context helps at 12B parameters (E4), we investigated whether additional cross-domain context — specifically, recent git code changes — could further improve RCA accuracy. We designed a five-condition experiment using real git commits from the three benchmark systems' public repositories.

**Methodology.** For each of 74 fault cases, we simulated deployment windows by selecting real commits from the corresponding repository. Commits were scored with a deterministic risk scorer (regex-based pattern matching for API changes, timeout modifications, error handling changes — zero LLM involvement). An independent verifier checked whether the LLM's commit attribution was structurally valid (Guardian Principle 3: independent verification with zero shared context).

**Table 6: E5 — Context Interference Effect (Gemma 3 12B, n=74)**

| Condition | Description | Accuracy | Δ vs Baseline |
|-----------|-------------|----------|---------------|
| Baseline | Telemetry only | 83.8% | — |
| + Topology | + service dependency graph | **86.5%** | **+2.7pp** |
| + Causal commit | + topology + correct causal commit + decoys | 71.6% | **−12.2pp** |
| + Decoy only | + topology + only non-causal commits | 60.8% | **−23.0pp** |
| + Misleading | + topology + high-risk commit for wrong service | 62.2% | **−21.6pp** |

Git change context **consistently degrades** RCA accuracy — even when the correct causal commit is present (−12.2pp). The adversarial conditions (decoy-only and misleading) cause catastrophic degradation (−21 to −23pp).

**Table 7: E5 — Per-fault-type accuracy across conditions**

| Fault | Baseline | + Topology | + Causal | + Decoy | + Misleading |
|-------|----------|-----------|---------|---------|-------------|
| CPU | 100.0% | 100.0% | 73.3% | 86.7% | 100.0% |
| MEM | 100.0% | 93.3% | 100.0% | 80.0% | 93.3% |
| DISK | 80.0% | 80.0% | 66.7% | 60.0% | 66.7% |
| DELAY | 73.3% | 73.3% | 66.7% | 33.3% | **6.7%** |
| LOSS | 64.3% | **85.7%** | 50.0% | 42.9% | 42.9% |

The most dramatic finding is DELAY under misleading conditions: accuracy drops from 73.3% to **6.7%** (1/15 correct). DELAY faults propagate latency across service boundaries, making telemetry ambiguous. When the LLM also receives a suspicious-looking commit for the wrong service, it anchors on the code change and abandons telemetry-based reasoning.

**Commit attribution analysis.** In the causal condition, the LLM attributed a commit in 35/74 cases; of these, only 42.9% (15/35) correctly identified the causal commit, despite the independent verifier confirming structural validity in 85.7% (30/35). This demonstrates that deterministic verification catches format errors but cannot detect semantic misdirection — a fundamental limitation of applying deterministic guardrails to probabilistic reasoning outputs.

**The Context Interference mechanism.** We propose the following explanation for why cross-domain context hurts even at 12B parameters:

1. **Telemetry signals** encode *runtime behavior* (latency spikes, error rates, CPU utilization)
2. **Git diffs** encode *static code structure* (changed functions, modified configs, new imports)
3. Cross-correlating these domains requires the LLM to reason: "this timeout change could explain this latency spike"
4. At 12B parameters, this cross-domain correlation exceeds reasoning capacity
5. The LLM **anchors** on the git diff (which looks like causal evidence) and **under-weights** telemetry (which is the actual signal)

The relationship between the two effects is:

| Effect | What hurts | Model threshold | Root cause |
|--------|-----------|----------------|------------|
| Capacity Threshold | Topology context | ~12B params | Same-domain signal overload |
| Context Interference | Git change context | Even at 12B | Cross-domain correlation exceeds capacity |

---

## 7. Discussion

### 7.1 When Does the LLM Add Value?

The results reveal a clear division of labor between deterministic rules and LLM reasoning. Rules handle clear-signal faults (CPU, MEM) with near-perfect accuracy and negligible latency. The LLM adds value on cascade-pattern faults (LOSS, DELAY) where the root cause service shows subtle anomalies while downstream services show dramatic symptoms. This finding suggests an ensemble strategy: route clear-signal faults to rules (18ms total for 375 cases) and cascade-pattern faults to the LLM (5.1s per case).

### 7.2 The Context Hierarchy: When More Hurts

E4 and E5 together reveal a hierarchy of context difficulty for LLM-based RCA:

1. **Same-domain, low-cardinality** (topology graphs with ~10 services): beneficial above 12B parameters
2. **Same-domain, high-cardinality** (topology with 45+ services, as in TrainTicket): beneficial but noisier
3. **Cross-domain** (code changes → runtime telemetry): harmful even at 12B parameters

This hierarchy has immediate architectural implications. The dominant pattern in production AIOps — "collect everything, inject everything" — is counterproductive. Context injection should follow a **progressive disclosure** strategy analogous to the progressive cost validation in security systems: start with telemetry only, add topology if confidence is low, and inject code changes only as a last resort with human review.

### 7.3 The Capacity Threshold in Practice

Our finding that topology context hurts sub-12B models has immediate practical implications. Organizations deploying LLM-based RCA should:

1. **Match graph complexity to model capacity**: Only inject full service topology for models above the capacity threshold (~12B for the codebase graphs used here). For smaller models, restrict context to direct neighbors of the anomalous service.
2. **Prefer direct-inference over thinking models for structured diagnostics**: Extended chain-of-thought is beneficial for open-ended reasoning but counterproductive when the task is structured pattern-matching against tabular telemetry data.
3. **Test topology injection empirically**: The threshold is likely task-dependent — simpler graphs or more focused topology subsets may be usable at lower parameter counts.
4. **Do not inject git change context without confidence gating**: E5 demonstrates that even correct causal commits degrade accuracy (−12.2pp). Change context should be reserved for low-confidence cases with human oversight.

### 7.4 Verifier Limitations and the Deterministic-Probabilistic Boundary

E5's independent verifier confirmed 85.7% of commit attributions as structurally valid — but only 42.9% were actually correct. This exposes a fundamental boundary: deterministic verification can validate *structure* but not *semantics*. This is consistent with the architectural principle: "LLMs should reason, deterministic systems should decide" — but E5 shows that when the LLM's reasoning is wrong, no deterministic system can catch the semantic error.

### 7.5 Open-Weight Models for Operational Intelligence

We deliberately chose open-weight models to demonstrate: (1) reproducibility, (2) data sovereignty, and (3) cost — zero marginal inference cost enables running RCA on every incident. The 89.2% accuracy with Gemma 3 12B (8.1 GB, running locally) is competitive with MuRCA's 88.9% and SynergyRCA's ~90% precision.

### 7.6 Threats to Validity

**External validity.** RCAEval uses controlled fault injection, not organic production failures.

**Cross-model comparison.** The Reasoning Architecture Paradox finding should be replicated with models from the same family to isolate parameter count from architecture effects.

**E5 deployment simulation.** Git commits are correlated with fault cases through simulated deployment windows.

**E4 sample size.** E4 uses 149 stratified cases.

**Prompt sensitivity.** Prompt engineering significantly impacted accuracy (14.6pp gap).

### 7.7 Future Work

1. Replicate the capacity threshold with models from a single family (Gemma 3 4B/12B/27B)
2. Confidence-gated change injection: implement a two-pass architecture for git context
3. Live deployment on a Kubernetes cluster
4. Topology pruning strategies
5. Test the Context Interference Effect with larger models (27B, 70B)
6. End-to-end self-healing with risk-tiered remediation validation

---

## 8. Conclusion

We presented ARIA, a five-layer self-healing framework for microservice architectures, and used it to reveal three novel findings about knowledge graph-augmented LLM reasoning for root cause analysis.

First, the **Capacity Threshold Effect**: injecting codebase knowledge graphs into LLM prompts degrades RCA accuracy below ~12B parameters (−5.4pp at 4B, −6.7pp at 8B) but improves it above (+4.1pp at 12B). This is the first empirical demonstration that more context can hurt LLM-based diagnostics when model capacity is insufficient.

Second, the **Reasoning Architecture Paradox**: a "thinking" model (Qwen 3 8B) performs worse than a smaller direct-inference model (Gemma 3 4B) on structured telemetry analysis, suggesting that extended chain-of-thought reasoning interferes with pattern-matching tasks.

Third, the **Context Interference Effect**: cross-domain context (git code changes) degrades RCA accuracy even for models above the capacity threshold — from 86.5% to 71.6% with causal commits, and to 60.8% with adversarial decoy commits. This reveals a hierarchy of context difficulty: same-domain structural context (topology) can help at sufficient model capacity, but cross-domain context (code → runtime) exceeds LLM reasoning capacity even at 12B parameters. The most vulnerable fault type (DELAY) drops from 73.3% to 6.7% under adversarial change context.

Together, these findings establish that the dominant AIOps assumption — that more context always helps — is empirically false, and that context injection strategies must be capacity-aware and domain-aware.

The best ARIA configuration (Gemma 3 12B + codebase topology, no change context) achieves 89.2% RCA accuracy on the RCAEval benchmark — competitive with MuRCA (88.9%, requiring custom neural network training) and SynergyRCA (~90% precision, requiring GPT-4o API) — using exclusively open-weight local models with zero API costs. All experiments, data, and code are open source and fully reproducible on consumer hardware.

---

## References

[1] Pham, L. H., et al. (2025). "RCAEval: A Benchmark for Root Cause Analysis of Microservice Systems with Telemetry Data." In Companion Proc. ACM Web Conf. 2025.

[2] Dang, Y., Lin, Q., & Huang, P. (2019). "AIOps: Real-World Challenges and Research Innovations." In Proc. ICSE-SEIP 2019, pp. 4-13.

[3] Chen, J., et al. (2024). "Automated Root Cause Analysis via Large Language Models for Cloud Incidents." In Proc. EuroSys 2024. Microsoft Research.

[4] Beyer, B., Jones, C., Petoff, J., & Murphy, N. R. (2016). Site Reliability Engineering: How Google Runs Production Systems. O'Reilly Media.

[5] Burns, B., Grant, B., Oppenheimer, D., Brewer, E., & Wilkes, J. (2016). "Borg, Omega, and Kubernetes." ACM Queue, 14(1), pp. 70-93.

[6] Google Cloud. (2024). "Online Boutique: Cloud-Native Microservices Demo Application." GitHub.

[7] Weaveworks. (2023). "Sock Shop: A Microservices Demo Application." GitHub.

[8] Zhou, X., et al. (2018). "Fault Analysis and Debugging of Microservice Systems." IEEE Transactions on Software Engineering, 47(2), pp. 243-260.

[9] He, J., Vero, M., Krasnopolska, G., & Vechev, M. (2025). "SecureForge: Engineering System Prompts for Safer Code." Stanford University.

[10] GALR Authors. (2026). "GALR: Graph-based Root Cause Localization and LLM-Assisted Recovery in Microservice Systems." MDPI.

[11] SynergyRCA Authors. (2026). "SynergyRCA: Zero-Shot Root Cause Analysis in Kubernetes Using StateGraph-Grounded LLMs." arXiv.

[12] MuRCA Authors. (2026). "MuRCA: A Multimodal Deep Learning System for Real-Time Root Cause Analysis." TechRxiv.

[13] RC-LLM Authors. (2026). "RC-LLM: Residual-Connection LLM for Multi-Source Root Cause Analysis." arXiv.

[14] Wu, Y., Yu, G., Jiang, Z., Li, Y., & Lyu, M. R. (2026). "AutoScope: Code Knowledge Enhanced Span-level Sampling for Distributed Tracing." ACM TOSEM.

[15] MicroRemed Authors. (2025). "MicroRemed: Benchmarking LLMs in Microservices Remediation." arXiv.

[16] LLM-ARF Authors. (2025). "LLM-Based Autonomous Remediation Framework for DevSecOps Pipelines." East Asia South Institute.

---

## Appendix A: Reproducibility

All experiments can be reproduced with:

```bash
# Clone the repository
git clone https://github.com/vyshakbellur/ARIA_Self_Healing_Framework.git
cd ARIA_Self_Healing_Framework

# Install dependencies
pip install -e ".[dev,benchmark]"

# Install Ollama and pull models
brew install ollama
ollama pull gemma3:4b && ollama pull qwen3:8b && ollama pull gemma3:12b

# Run E1+E2 (375 cases, ~18 seconds)
python3 -m aria.benchmark --data-dir aria_live/data/data --experiments E1 E2

# Run E4 Capacity Threshold Ablation (149 cases × 3 models × 2 conditions)
python3 aria_ablation_v3_multimodel.py --data-dir aria_live/data/data --model gemma3:4b
python3 aria_ablation_v3_multimodel.py --data-dir aria_live/data/data --model qwen3:8b
python3 aria_ablation_v3_multimodel.py --data-dir aria_live/data/data --model gemma3:12b

# Run E5 Context Interference (74 cases × 5 conditions, ~2-3 hours)
python3 aria_experiment_e5_change_aware.py --data-dir aria_live/data/data --repos-dir repos --model gemma3:12b --max-per-system 25 --conditions baseline topology causal decoy_only misleading
```

Hardware requirements: Apple Silicon (M1/M2/M3/M5) or any machine with ≥16GB RAM capable of running Ollama. Gemma 3 12B (~8.1 GB) is the largest model required. No GPU server needed.

Data: The RCAEval dataset is publicly available at https://github.com/phamquiluan/RCAEval.
