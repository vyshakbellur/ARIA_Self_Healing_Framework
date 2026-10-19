# Contributing to ARIA

> Current research onboarding: follow [README](README.md) and the
> [developer handoff](docs/DEVELOPER_HANDOFF.md). The historical benchmark guide
> below is retained for context, not the default setup. Use `pip install -e ".[dev]"`
> and `python -m pytest -q -rs` for offline work; no model or dataset is required.

Thank you for your interest in contributing to ARIA! This document provides guidelines and instructions for contributing.

## Getting Started

### Prerequisites

- Python 3.10+
- [Ollama](https://ollama.com/) (for LLM-powered RCA experiments)
- Git

### Setup

```bash
# Clone the repository
git clone https://github.com/vyshakbellur/ARIA_Self_Healing_Framework.git
cd ARIA_Self_Healing_Framework

# Create a virtual environment
python -m venv .venv
source .venv/bin/activate  # macOS/Linux

# Install with all development dependencies
pip install -e ".[dev,llm,benchmark]"

# Pull the LLM model (for E3 experiments)
ollama pull gemma3:4b

# Download the RCAEval benchmark dataset (~6.2 GB)
python aria_live/download_rcaeval.py
```

### Verify Your Setup

```bash
# Run the test suite
pytest tests/ -v

# Run a quick benchmark smoke test (10 cases)
python -m aria.benchmark --data-dir aria_live/data/data --experiments e1 e2 --max-cases 10
```

Report the actual test counts and benchmark outcomes for your checkout. Passing
software tests does not establish diagnosis accuracy or production readiness;
benchmark results depend on the dataset, configuration and model.

### Repository hygiene

Keep downloaded datasets, cloned benchmark repositories, local captures, credentials
and temporary test output out of commits. The `experiments/runs/`,
`experiments/external/` and `experiments/local-benchmark/` directories are local
artifacts, not disposable data: preserve frozen evidence even though Git ignores it.
Publish only explicitly reviewed, licensed, sanitized research artifacts through a
separate release process. Track reusable source, tests and experiment configuration.
Do not use blanket cleanup commands on experiment directories.

---

## Project Structure

```
aria/                          # Core framework (this is what you contribute to)
├── layers/
│   ├── detection.py           # Layer 2: 7-signal anomaly detection
│   ├── rca.py                 # Layer 3: Rule-based root cause analysis
│   ├── llm_rca.py             # Layer 3+: LLM-powered RCA
│   └── remediation.py         # Layer 4: Risk-tiered remediation
├── config/
│   ├── baselines.py           # Known-good service baselines
│   └── codebase_graphs.py     # Service topology + code mappings
├── knowledge_graph/
│   └── extractor.py           # Static code parser (Java/Go/Python)
├── benchmark/
│   ├── __init__.py            # RCAEval experiment runner
│   └── __main__.py            # CLI entry point
├── cli.py                     # Unified CLI
└── output/                    # Formatted output utilities

tests/                         # Test suite
aria_paper/                    # Paper figures and manuscript
```

---

## How to Contribute

### Reporting Issues

- Use [GitHub Issues](https://github.com/vyshakbellur/ARIA_Self_Healing_Framework/issues) to report bugs or request features
- Include the Python version, OS, and steps to reproduce
- For benchmark issues, include the case name (e.g., `re1ob_adservice_cpu_1`)

### Pull Request Process

1. **Fork** the repository and create a feature branch from `main`
2. **Write tests** for any new functionality
3. **Run the full test suite** before submitting:
   ```bash
   pytest tests/ -v
   ```
4. **Run a benchmark regression check** (at least 20 cases):
   ```bash
   python -m aria.benchmark --data-dir aria_live/data/data --experiments e1 e2 --max-cases 20
   ```
5. **Submit a PR** with a clear description of the change

### Areas Where Help Is Needed

| Area | Difficulty | Description |
|---|---|---|
| **New detection signals** | 🟢 Easy | Add signals to `_SIGNAL_PIPELINE` in `detection.py` |
| **More LLM providers** | 🟢 Easy | Add to `PROVIDERS` dict in `llm_rca.py` |
| **Knowledge graph parsers** | 🟡 Medium | Extend `extractor.py` for Rust, TypeScript, etc. |
| **Live Kubernetes integration** | 🔴 Hard | Connect to Prometheus/OTel for real-time telemetry |
| **Confidence calibration** | 🔴 Hard | The LLM is ~0.95 confident even when wrong (see fig9) |

---

## Code Style

### General Rules

- **Type hints** on all public function signatures
- **Docstrings** on all public functions (Google style)
- **No magic numbers** — use `DetectionConfig` for thresholds and weights
- **Max line length**: 100 characters
- **Imports**: stdlib → third-party → local (enforced by `ruff`)

### Adding a New Detection Signal

The detection module uses a signal registry pattern. To add a new signal:

```python
# 1. Write the detector function in aria/layers/detection.py
def _check_my_signal(
    curr: dict[str, Any], base: dict[str, Any], cfg: DetectionConfig
) -> tuple[dict, float] | None:
    """Signal N: Describe what this detects."""
    # ... detection logic ...
    if not triggered:
        return None
    return ({"metric": value, "score": round(score, 3)}, score * cfg.w_my_signal)

# 2. Add the weight to DetectionConfig
@dataclass(frozen=True)
class DetectionConfig:
    w_my_signal: float = 0.15  # Add your weight

# 3. Register in the pipeline
_SIGNAL_PIPELINE = [
    ...
    ("my_signal", _check_my_signal),  # Add here
]

# 4. Add a test in tests/test_aria.py
def test_my_signal_detected(self, healthy_baseline):
    """My signal should fire when ..."""
    current = {...}
    anomalies = detect_anomalies(current, healthy_baseline)
    assert "my_signal" in anomalies[0]["signals"]
```

### Adding an LLM Provider

Add to the `PROVIDERS` dict in `aria/layers/llm_rca.py`:

```python
PROVIDERS = {
    "ollama": _call_ollama,
    "gemini": _call_gemini,
    "openai": _call_openai,
    "my_provider": _call_my_provider,  # Add here
}
```

---

## Testing

### Running Tests

```bash
# Full suite
pytest tests/ -v

# Specific test class
pytest tests/test_aria.py::TestDetection -v

# With coverage (install pytest-cov first)
pytest tests/ --cov=aria --cov-report=term-missing
```

### Writing Tests

- Place tests in `tests/test_aria.py` (or create new `test_*.py` files)
- Use fixtures for telemetry data (see `healthy_baseline` fixture)
- Test both positive cases (signal fires) and negative cases (no false positives)
- Import checks ensure modules remain importable after refactoring

---

## Benchmark Experiments

| Experiment | Command | What It Tests |
|---|---|---|
| **E1** (Detection) | `--experiments e1` | Can ARIA detect the anomaly? |
| **E2** (Rule RCA) | `--experiments e1 e2` | Can rules identify the root cause? |
| **E3** (LLM RCA) | `--experiments e1 e2 e3` | Does the LLM improve accuracy? |

### Running the Full Benchmark

```bash
# E1 + E2: All 375 cases (~30 seconds)
python -m aria.benchmark --data-dir aria_live/data/data --experiments e1 e2

# E3: Stratified 75 cases with LLM (~6 minutes, requires Ollama)
python -m aria.benchmark --data-dir aria_live/data/data --experiments e1 e2 e3 --max-cases 75
```

### Baseline Numbers

Historical exploratory scores below are NOT merge gates. Correcting leakage,
denominators or unsupported claims takes precedence over preserving a score:

| Metric | Minimum Acceptable | Current |
|---|---|---|
| Detection rate (E1) | ≥ 95% | 98.4% |
| Rule RCA accuracy (E2) | ≥ 80% | 85.9% |
| LLM RCA accuracy (E3) | ≥ 85% | 90.5% |

---

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
