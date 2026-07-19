# ARIA — Adaptive Runtime Incident Analyzer

**LLM-augmented self-healing framework for microservice architectures.**

ARIA bridges the gap between runtime telemetry and source code by combining multi-signal anomaly detection, codebase knowledge graphs, and LLM-powered root cause analysis.

```
┌─────────────────────────────────────────────────────────────────┐
│                         ARIA Pipeline                          │
│                                                                 │
│  Telemetry ─→ 7-Signal ─→ Validation ─→ RCA ─→ Remediation    │
│  Ingestion    Detector     Gate          ├─ Rule-based         │
│                                          └─ LLM (Gemma 3)     │
│                                              ↑                  │
│                              Knowledge Graph ─┘                 │
│                         (Service topology + code mapping)       │
└─────────────────────────────────────────────────────────────────┘
```

## Results

Evaluated on **375 real failure cases** from the [RCAEval benchmark](https://github.com/phamquiluan/RCAEval) (ISSTA 2024), spanning 3 production-grade microservice systems and 5 fault types:

| Metric | Value |
|---|---|
| Anomaly detection rate | **98.4%** |
| Rule-based RCA accuracy | 85.9% |
| LLM RCA accuracy (Gemma 3, 4B) | **90.5%** (+5.4pp) |
| LLM inference latency | 5.1s mean / 7.0s P95 |

The LLM provides the biggest gains exactly where rules fail:
- **Packet loss**: +14.3pp (57% → 71%)
- **Latency injection**: +13.3pp (73% → 87%)
- **Disk I/O**: +6.7pp (93% → 100%)

## Quick Start

```bash
# Clone
git clone https://github.com/vyshakbellur/ARIA_Self_Healing_Framework.git
cd ARIA_Self_Healing_Framework

# Install
pip install -e ".[benchmark,llm]"

# Run benchmark (requires RCAEval data — see below)
python -m aria.benchmark --data-dir aria_live/data/data --experiment e1e2

# Run with LLM (requires Ollama + gemma3:4b)
ollama pull gemma3:4b
python -m aria.benchmark --data-dir aria_live/data/data --experiment e3 --sample 75
```

## Architecture

```
aria/
├── __init__.py
├── cli.py                     # Unified CLI entry point
├── config/
│   ├── baselines.py           # Known-good service baselines
│   └── codebase_graphs.py     # Service topology + code mappings
├── layers/
│   ├── detection.py           # Layer 2: 7-signal anomaly detection
│   ├── rca.py                 # Layer 3: Rule-based root cause analysis
│   ├── llm_rca.py             # Layer 3+: LLM-powered RCA (Ollama/Gemini/OpenAI)
│   └── remediation.py         # Layer 4: Risk-tiered remediation
├── knowledge_graph/
│   └── extractor.py           # Static code parser (Java/Go/Python)
├── benchmark/
│   ├── __init__.py             # RCAEval experiment runner
│   └── __main__.py             # CLI: python -m aria.benchmark
└── output/
    └── __init__.py             # Formatted output utilities
```

### The 5 Layers

| Layer | Purpose | Implementation |
|---|---|---|
| **1. Telemetry Ingestion** | Normalize metrics from Prometheus/OTel | `benchmark/__init__.py` (RCAEval adapter) |
| **2. Anomaly Detection** | 7 independent signals, composite severity | `layers/detection.py` |
| **3. Root Cause Analysis** | Rule-based + LLM ensemble | `layers/rca.py` + `layers/llm_rca.py` |
| **4. Remediation** | Risk-tiered actions (restart → scale → rollback) | `layers/remediation.py` |
| **5. Escalation** | Route to code owners via knowledge graph | `knowledge_graph/extractor.py` |

### Detection Signals

1. **New HTTP error codes** — weight 0.35
2. **Error rate increase** — weight 0.30
3. **CPU spike** — weight 0.25
4. **Latency degradation** (z-score) — weight 0.20
5. **Memory spike** — weight 0.20
6. **Slow request ratio** (>3s SLA) — weight 0.10
7. **Traffic volume anomaly** — weight 0.05

## Benchmark Systems

| System | Services | Endpoints | Source |
|---|---|---|---|
| [Online Boutique](https://github.com/GoogleCloudPlatform/microservices-demo) | 12 | 43 | Google Cloud |
| [Sock Shop](https://github.com/microservices-demo/microservices-demo) | 14 | ~30 | Weaveworks |
| [TrainTicket](https://github.com/FudanSELab/train-ticket) | 41 | ~100+ | Fudan University |

## Data

The RCAEval dataset (6.2 GB) contains real Kubernetes telemetry from fault-injected microservice deployments. Download:

```bash
python aria_live/download_rcaeval.py
```

This downloads 375 failure cases (5 fault types × 5 services × 5 repetitions × 3 systems), each containing ~4,200 time-series data points of CPU, memory, latency, and error metrics.

## LLM Setup

ARIA uses **Ollama** for local, free, reproducible LLM inference:

```bash
# Install Ollama (macOS)
brew install ollama

# Pull the model
ollama pull gemma3:4b

# Verify
ollama list
```

Alternatively, set environment variables for cloud providers:
```bash
export GEMINI_API_KEY="..."   # Google Gemini
export OPENAI_API_KEY="..."   # OpenAI GPT-4
```

## Paper

Research paper and publication-quality figures are in `aria_paper/`:

```bash
# Generate all 14 figures
python aria_paper/generate_figures.py
python aria_paper/generate_figures_extended.py
```

## License

MIT

## Citation

```bibtex
@article{bellur2026aria,
  title={ARIA: LLM-Augmented Self-Healing for Microservice Architectures},
  author={Bellur, Vyshak},
  year={2026}
}
```
