"""
ARIA Layer 2: Anomaly Detection

Compares current telemetry snapshot against a known-good baseline
using seven independent signals:

  1. New HTTP error status codes    (weight: 0.35)
  2. Error rate increase            (weight: 0.30)
  3. CPU spike                      (weight: 0.25)
  4. Latency degradation (z-score)  (weight: 0.20)
  5. Memory spike                   (weight: 0.20)
  6. Slow request ratio (>SLA)      (weight: 0.10)
  7. Traffic volume anomaly         (weight: 0.05)

Returns a ranked list of anomalies sorted by composite severity score.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


# ─────────────────────────────────────────────────────────────────────────────
# Configuration — all tunable parameters in one place
# ─────────────────────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class DetectionConfig:
    """All detection thresholds and weights, centralized for tuning."""

    # Signal weights (must sum to ≤ 1.65 for normalization headroom)
    w_error_codes: float = 0.35
    w_error_rate: float = 0.30
    w_cpu: float = 0.25
    w_latency: float = 0.20
    w_memory: float = 0.20
    w_slow_ratio: float = 0.10
    w_traffic: float = 0.05

    # Thresholds
    error_rate_min_delta: float = 0.05       # Minimum error rate increase
    latency_z_threshold: float = 2.0         # Z-score to trigger latency signal
    slow_ratio_multiplier: float = 2.0       # Current / baseline threshold
    traffic_drop_ratio: float = 0.5          # Below this = traffic drop
    traffic_spike_ratio: float = 3.0         # Above this = traffic spike
    cpu_ratio_threshold: float = 2.0         # CPU current/baseline ratio
    cpu_absolute_threshold: float = 80.0     # CPU % absolute threshold
    mem_ratio_threshold: float = 2.0         # Memory current/baseline ratio
    mem_absolute_delta: float = 100_000      # Minimum absolute memory delta (bytes)
    sla_seconds: float = 3.0                 # SLA threshold for slow requests
    severity_floor: float = 0.05             # Minimum severity to report

    # Severity levels
    critical_threshold: float = 0.8
    warning_threshold: float = 0.6
    watch_threshold: float = 0.3


DEFAULT_CONFIG = DetectionConfig()


# ─────────────────────────────────────────────────────────────────────────────
# Signal Detectors — each returns (signal_dict, weighted_score) or None
# ─────────────────────────────────────────────────────────────────────────────

def _check_new_error_codes(
    curr: dict[str, Any], base: dict[str, Any], cfg: DetectionConfig
) -> tuple[dict, float] | None:
    """Signal 1: Detect new HTTP 4xx/5xx status codes not seen in baseline."""
    curr_errors = {s: v for s, v in curr["statuses"].items() if s.startswith(("4", "5"))}
    base_errors = {s: v for s, v in base["statuses"].items() if s.startswith(("4", "5"))}
    new_codes = set(curr_errors) - set(base_errors)

    if not new_codes:
        return None

    score = min(1.0, 0.4 + sum(curr_errors.get(c, 0) for c in new_codes))
    return (
        {"codes": sorted(new_codes), "score": round(score, 3)},
        score * cfg.w_error_codes,
    )


def _check_error_rate(
    curr: dict[str, Any], base: dict[str, Any], cfg: DetectionConfig
) -> tuple[dict, float] | None:
    """Signal 2: Detect increased error rate (chi-squared proxy)."""
    curr_rate = sum(v for s, v in curr["statuses"].items() if s.startswith(("4", "5")))
    base_rate = sum(v for s, v in base["statuses"].items() if s.startswith(("4", "5")))
    delta = curr_rate - base_rate

    if delta <= cfg.error_rate_min_delta:
        return None

    score = min(1.0, delta * 8)
    return (
        {
            "current": round(curr_rate, 3),
            "baseline": round(base_rate, 3),
            "delta": round(delta, 3),
            "score": round(score, 3),
        },
        score * cfg.w_error_rate,
    )


def _check_latency(
    curr: dict[str, Any], base: dict[str, Any], cfg: DetectionConfig
) -> tuple[dict, float] | None:
    """Signal 3: Detect latency degradation via z-score."""
    avg_time = curr.get("avg_time_ms")
    base_mean = base.get("avg_time_ms")
    base_std = base.get("avg_time_stddev")

    if avg_time is None or base_mean is None or not base_std or base_std <= 0:
        return None

    z = (avg_time - base_mean) / base_std
    if z <= cfg.latency_z_threshold:
        return None

    score = min(1.0, (z - cfg.latency_z_threshold) / 10.0)
    return (
        {
            "current_ms": avg_time,
            "baseline_ms": base_mean,
            "z_score": round(z, 2),
            "score": round(score, 3),
        },
        score * cfg.w_latency,
    )


def _check_slow_ratio(
    curr: dict[str, Any], base: dict[str, Any], cfg: DetectionConfig
) -> tuple[dict, float] | None:
    """Signal 4: Detect spike in requests exceeding SLA threshold."""
    curr_slow = curr.get("slow_ratio_3s", 0)
    base_slow = base.get("slow_ratio_3s", 0)

    if base_slow <= 0 or curr_slow <= base_slow * cfg.slow_ratio_multiplier:
        return None

    score = min(1.0, (curr_slow - base_slow) / base_slow * 0.5)
    return (
        {
            "current_ratio": round(curr_slow, 3),
            "baseline_ratio": round(base_slow, 3),
            "score": round(score, 3),
        },
        score * cfg.w_slow_ratio,
    )


def _check_traffic_volume(
    curr: dict[str, Any], base: dict[str, Any], cfg: DetectionConfig
) -> tuple[dict, float] | None:
    """Signal 5: Detect abnormal traffic volume (spike or drop)."""
    curr_tpm = curr.get("tpm") or 0
    base_tpm = base.get("tpm") or 0

    if base_tpm <= 0:
        return None

    ratio = curr_tpm / base_tpm
    if cfg.traffic_drop_ratio <= ratio <= cfg.traffic_spike_ratio:
        return None

    score = min(1.0, abs(1.0 - ratio) * 0.4)
    direction = "spike" if ratio > 1 else "drop"
    return (
        {
            "current_tpm": curr_tpm,
            "baseline_tpm": base_tpm,
            "ratio": round(ratio, 2),
            "direction": direction,
            "score": round(score, 3),
        },
        score * cfg.w_traffic,
    )


def _check_cpu(
    curr: dict[str, Any], base: dict[str, Any], cfg: DetectionConfig
) -> tuple[dict, float] | None:
    """Signal 6: Detect CPU usage spike."""
    curr_cpu = curr.get("_cpu_usage", 0)
    base_cpu = base.get("_cpu_usage", 0)

    if base_cpu <= 0:
        return None

    ratio = curr_cpu / max(base_cpu, 0.1)
    if not (ratio > cfg.cpu_ratio_threshold or
            (curr_cpu > cfg.cpu_absolute_threshold and curr_cpu > base_cpu * 1.5)):
        return None

    score = min(1.0, (ratio - 1.0) / 5.0)
    return (
        {
            "current_pct": round(curr_cpu, 2),
            "baseline_pct": round(base_cpu, 2),
            "ratio": round(ratio, 2),
            "score": round(score, 3),
        },
        score * cfg.w_cpu,
    )


def _check_memory(
    curr: dict[str, Any], base: dict[str, Any], cfg: DetectionConfig
) -> tuple[dict, float] | None:
    """Signal 7: Detect memory usage spike."""
    curr_mem = curr.get("_memory_usage", 0)
    base_mem = base.get("_memory_usage", 0)

    if base_mem <= 0:
        return None

    ratio = curr_mem / max(base_mem, 0.1)
    if not (ratio > cfg.mem_ratio_threshold or
            (curr_mem > base_mem * 1.5 and abs(curr_mem - base_mem) > cfg.mem_absolute_delta)):
        return None

    score = min(1.0, (ratio - 1.0) / 5.0)
    return (
        {
            "current_bytes": round(curr_mem, 0),
            "baseline_bytes": round(base_mem, 0),
            "ratio": round(ratio, 2),
            "score": round(score, 3),
        },
        score * cfg.w_memory,
    )


# ─────────────────────────────────────────────────────────────────────────────
# Signal registry — ordered list for the detection pipeline
# ─────────────────────────────────────────────────────────────────────────────
_SIGNAL_PIPELINE = [
    ("new_error_codes", _check_new_error_codes),
    ("error_rate_increase", _check_error_rate),
    ("latency_degradation", _check_latency),
    ("slow_request_spike", _check_slow_ratio),
    ("traffic_volume_anomaly", _check_traffic_volume),
    ("cpu_spike", _check_cpu),
    ("memory_spike", _check_memory),
]


def _classify_severity(score: float, cfg: DetectionConfig) -> str:
    """Map a numeric severity score to a human-readable level."""
    if score > cfg.critical_threshold:
        return "CRITICAL"
    if score > cfg.warning_threshold:
        return "WARNING"
    if score > cfg.watch_threshold:
        return "WATCH"
    return "INFO"


# ─────────────────────────────────────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────────────────────────────────────

def detect_anomalies(
    current: dict[str, Any],
    baseline: dict[str, Any],
    config: DetectionConfig | None = None,
) -> list[dict[str, Any]]:
    """Compare current telemetry against baseline, return ranked anomalies.

    Args:
        current:  Live telemetry snapshot (ARIA format, keyed by endpoint).
        baseline: Known-good baseline snapshot (same format).
        config:   Detection thresholds and weights. Uses DEFAULT_CONFIG if None.

    Returns:
        List of anomaly dicts sorted by severity_score (descending).
        Each anomaly contains: endpoint, severity_score, level, downstream,
        signals (dict of detected signal details), current_data.
    """
    cfg = config or DEFAULT_CONFIG
    anomalies: list[dict[str, Any]] = []

    for endpoint, curr_data in current.items():
        if endpoint.startswith("_"):
            continue

        base_data = baseline.get(endpoint)
        if not base_data:
            continue

        signals: dict[str, dict] = {}
        severity_score = 0.0

        # Run each signal detector
        for signal_name, detector in _SIGNAL_PIPELINE:
            result = detector(curr_data, base_data, cfg)
            if result is not None:
                signal_data, weighted = result
                signals[signal_name] = signal_data
                severity_score += weighted

        severity_score = round(min(1.0, severity_score), 3)

        if severity_score > cfg.severity_floor:
            anomalies.append({
                "endpoint": endpoint,
                "severity_score": severity_score,
                "level": _classify_severity(severity_score, cfg),
                "downstream": curr_data.get("downstream", "unknown"),
                "signals": signals,
                "current_data": curr_data,
            })

    anomalies.sort(key=lambda a: a["severity_score"], reverse=True)
    return anomalies
