"""
ARIA Test Suite

Validates the core detection and RCA pipeline against known-good inputs.
"""

import pytest
from aria.layers.detection import detect_anomalies, DetectionConfig, DEFAULT_CONFIG


# ─────────────────────────────────────────────────────────────────────────────
# Fixtures — realistic telemetry snapshots
# ─────────────────────────────────────────────────────────────────────────────

def _make_endpoint(
    statuses=None, avg_time_ms=50, avg_time_stddev=5,
    slow_ratio_3s=0.01, tpm=100, cpu=5.0, mem=200_000,
    downstream="unknown",
):
    """Build a telemetry endpoint dict with sensible defaults."""
    return {
        "statuses": statuses or {"200": 0.95, "201": 0.05},
        "avg_time_ms": avg_time_ms,
        "avg_time_stddev": avg_time_stddev,
        "slow_ratio_3s": slow_ratio_3s,
        "tpm": tpm,
        "_cpu_usage": cpu,
        "_memory_usage": mem,
        "downstream": downstream,
    }


@pytest.fixture
def healthy_baseline():
    """Known-good baseline: 3 services, all normal."""
    return {
        "/api/cart": _make_endpoint(cpu=5.0, mem=200_000, avg_time_ms=50),
        "/api/checkout": _make_endpoint(cpu=8.0, mem=300_000, avg_time_ms=120),
        "/api/frontend": _make_endpoint(cpu=3.0, mem=150_000, avg_time_ms=30),
    }


# ─────────────────────────────────────────────────────────────────────────────
# Tests: Detection
# ─────────────────────────────────────────────────────────────────────────────

class TestDetection:
    """Test the 7-signal anomaly detection pipeline."""

    def test_no_anomalies_when_identical(self, healthy_baseline):
        """Identical current = baseline should produce zero anomalies."""
        anomalies = detect_anomalies(healthy_baseline, healthy_baseline)
        assert anomalies == []

    def test_cpu_spike_detected(self, healthy_baseline):
        """A CPU spike from 5% to 92% should be detected."""
        current = {
            "/api/cart": _make_endpoint(cpu=92.0, mem=200_000, avg_time_ms=50),
            "/api/checkout": _make_endpoint(cpu=8.0, mem=300_000, avg_time_ms=120),
            "/api/frontend": _make_endpoint(cpu=3.0, mem=150_000, avg_time_ms=30),
        }
        anomalies = detect_anomalies(current, healthy_baseline)

        assert len(anomalies) == 1
        assert anomalies[0]["endpoint"] == "/api/cart"
        assert "cpu_spike" in anomalies[0]["signals"]
        assert anomalies[0]["severity_score"] > 0.05

    def test_memory_spike_detected(self, healthy_baseline):
        """A 10x memory increase should be detected."""
        current = {
            "/api/cart": _make_endpoint(cpu=5.0, mem=2_000_000, avg_time_ms=50),
            "/api/checkout": _make_endpoint(cpu=8.0, mem=300_000, avg_time_ms=120),
            "/api/frontend": _make_endpoint(cpu=3.0, mem=150_000, avg_time_ms=30),
        }
        anomalies = detect_anomalies(current, healthy_baseline)

        assert len(anomalies) == 1
        assert "memory_spike" in anomalies[0]["signals"]

    def test_latency_degradation_detected(self, healthy_baseline):
        """Latency jump from 50ms to 500ms (z=90) should trigger."""
        current = {
            "/api/cart": _make_endpoint(cpu=5.0, mem=200_000, avg_time_ms=500),
            "/api/checkout": _make_endpoint(cpu=8.0, mem=300_000, avg_time_ms=120),
            "/api/frontend": _make_endpoint(cpu=3.0, mem=150_000, avg_time_ms=30),
        }
        anomalies = detect_anomalies(current, healthy_baseline)

        assert len(anomalies) >= 1
        cart = [a for a in anomalies if a["endpoint"] == "/api/cart"]
        assert len(cart) == 1
        assert "latency_degradation" in cart[0]["signals"]

    def test_new_error_code_detected(self, healthy_baseline):
        """A new 500 error code should be detected."""
        current = {
            "/api/cart": _make_endpoint(
                statuses={"200": 0.80, "500": 0.20},
                cpu=5.0, mem=200_000, avg_time_ms=50,
            ),
            "/api/checkout": _make_endpoint(cpu=8.0, mem=300_000, avg_time_ms=120),
            "/api/frontend": _make_endpoint(cpu=3.0, mem=150_000, avg_time_ms=30),
        }
        anomalies = detect_anomalies(current, healthy_baseline)

        assert len(anomalies) >= 1
        cart = [a for a in anomalies if a["endpoint"] == "/api/cart"]
        assert "new_error_codes" in cart[0]["signals"]

    def test_multiple_anomalies_ranked_by_severity(self, healthy_baseline):
        """When two endpoints are anomalous, they should be ranked by severity."""
        current = {
            "/api/cart": _make_endpoint(cpu=92.0, mem=200_000, avg_time_ms=50),
            "/api/checkout": _make_endpoint(cpu=50.0, mem=300_000, avg_time_ms=120),
            "/api/frontend": _make_endpoint(cpu=3.0, mem=150_000, avg_time_ms=30),
        }
        anomalies = detect_anomalies(current, healthy_baseline)

        assert len(anomalies) == 2
        assert anomalies[0]["severity_score"] >= anomalies[1]["severity_score"]

    def test_severity_levels(self, healthy_baseline):
        """Severity classification: INFO < WATCH < WARNING < CRITICAL."""
        current = {
            "/api/cart": _make_endpoint(cpu=95.0, mem=3_000_000, avg_time_ms=2000),
            "/api/checkout": _make_endpoint(cpu=8.0, mem=300_000, avg_time_ms=120),
            "/api/frontend": _make_endpoint(cpu=3.0, mem=150_000, avg_time_ms=30),
        }
        anomalies = detect_anomalies(current, healthy_baseline)
        levels = {a["level"] for a in anomalies}
        # With CPU + MEM + latency all spiked, should hit WARNING or CRITICAL
        assert levels & {"WARNING", "CRITICAL"}

    def test_private_endpoints_skipped(self, healthy_baseline):
        """Endpoints starting with '_' should be ignored."""
        current = dict(healthy_baseline)
        current["_internal"] = _make_endpoint(cpu=99.0)
        anomalies = detect_anomalies(current, healthy_baseline)
        assert all(a["endpoint"] != "_internal" for a in anomalies)

    def test_custom_config(self, healthy_baseline):
        """Custom config with higher severity floor filters more aggressively."""
        current = {
            "/api/cart": _make_endpoint(cpu=15.0, mem=200_000, avg_time_ms=50),
            "/api/checkout": _make_endpoint(cpu=8.0, mem=300_000, avg_time_ms=120),
            "/api/frontend": _make_endpoint(cpu=3.0, mem=150_000, avg_time_ms=30),
        }
        # With default config, small CPU bump might be detected
        strict = DetectionConfig(severity_floor=0.5)
        anomalies = detect_anomalies(current, healthy_baseline, config=strict)
        # Strict floor should filter out mild anomalies
        assert all(a["severity_score"] > 0.5 for a in anomalies)


# ─────────────────────────────────────────────────────────────────────────────
# Tests: Config
# ─────────────────────────────────────────────────────────────────────────────

class TestConfig:
    """Test the DetectionConfig dataclass."""

    def test_default_config_is_frozen(self):
        """Config should be immutable."""
        with pytest.raises(AttributeError):
            DEFAULT_CONFIG.w_cpu = 0.99

    def test_custom_config_overrides(self):
        """Custom config should override defaults."""
        cfg = DetectionConfig(w_cpu=0.50, latency_z_threshold=3.0)
        assert cfg.w_cpu == 0.50
        assert cfg.latency_z_threshold == 3.0
        assert cfg.w_error_codes == 0.35  # unchanged


# ─────────────────────────────────────────────────────────────────────────────
# Tests: RCA
# ─────────────────────────────────────────────────────────────────────────────

class TestRCA:
    """Test the rule-based root cause analysis."""

    def test_rca_import(self):
        """RCA module should be importable."""
        from aria.layers.rca import analyze_root_cause
        assert callable(analyze_root_cause)

    def test_llm_rca_import(self):
        """LLM RCA module should be importable."""
        from aria.layers.llm_rca import llm_analyze_root_cause
        assert callable(llm_analyze_root_cause)


# ─────────────────────────────────────────────────────────────────────────────
# Tests: Knowledge Graph
# ─────────────────────────────────────────────────────────────────────────────

class TestKnowledgeGraph:
    """Test the code knowledge graph extractor."""

    def test_extractor_import(self):
        """Extractor module should be importable."""
        from aria.knowledge_graph.extractor import extract_service_graph
        assert callable(extract_service_graph)

    def test_codebase_graphs_have_data(self):
        """Codebase graphs config should have endpoint mappings."""
        from aria.config.codebase_graphs import CODEBASE_GRAPH_PORTFOLIO
        # The graph is endpoint-keyed, not system-keyed
        assert len(CODEBASE_GRAPH_PORTFOLIO) > 0
        # Each entry should have code-level metadata
        first_key = next(iter(CODEBASE_GRAPH_PORTFOLIO))
        assert isinstance(CODEBASE_GRAPH_PORTFOLIO[first_key], dict)
