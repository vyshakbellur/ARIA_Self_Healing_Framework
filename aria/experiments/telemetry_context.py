"""Deterministic telemetry summaries shared across context treatments."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

ROBUST_SCALE_POLICY_VERSION = "median-mad-relative-floor/v2"

@dataclass(frozen=True)
class MetricDelta:
    """Robust pre/post change for one canonical metric series."""

    metric: str
    service: str
    indicator: str
    pre_median: float
    post_median: float
    delta: float
    robust_effect: float

    def render(self) -> str:
        return (
            f"{self.metric}: pre_median={self.pre_median:.6g}, "
            f"post_median={self.post_median:.6g}, delta={self.delta:+.6g}, "
            f"robust_effect={self.robust_effect:.6g}"
        )


def _metric_identity(column: str) -> tuple[str, str]:
    if "_" not in column:
        return "unknown", column
    return tuple(column.rsplit("_", 1))


def filter_metric_frame(
    frame: Any, allowed_services: set[str] | frozenset[str]
) -> tuple[Any, tuple[str, ...]]:
    """Apply a calibration-frozen service vocabulary to an evaluation frame."""
    if "time" not in frame.columns:
        raise ValueError("metrics must include a time column")
    if not allowed_services:
        raise ValueError("allowed_services cannot be empty")
    kept = ["time"]
    excluded = []
    for column in frame.columns:
        if column == "time":
            continue
        service, _ = _metric_identity(str(column))
        if service in allowed_services:
            kept.append(column)
        else:
            excluded.append(str(column))
    if len(kept) == 1:
        raise ValueError("no metric columns match the frozen service vocabulary")
    return frame.loc[:, kept].copy(), tuple(sorted(excluded))


def compute_metric_deltas(before: Any, after: Any) -> tuple[MetricDelta, ...]:
    """Compute stable robust effects without imputing absent telemetry."""
    if "time" not in before.columns or "time" not in after.columns:
        raise ValueError("pre/post metrics must include a time column")
    if before.empty or after.empty:
        raise ValueError("pre/post metrics must both be non-empty")
    if set(before.columns) != set(after.columns):
        raise ValueError("pre/post metrics must have identical columns")

    deltas = []
    for column in sorted(name for name in before.columns if name != "time"):
        pre_values = before[column].dropna()
        post_values = after[column].dropna()
        if pre_values.empty or post_values.empty:
            continue
        pre_median = float(pre_values.median())
        post_median = float(post_values.median())
        if not math.isfinite(pre_median) or not math.isfinite(post_median):
            continue
        median_absolute_deviation = float((pre_values - pre_median).abs().median())
        delta = post_median - pre_median
        # Constant-zero counters are common. A machine-epsilon denominator lets
        # harmless floating noise dominate the ranking, so retain sensitivity to
        # real zero-to-nonzero changes while bounding the relative noise floor.
        relative_noise_floor = max(abs(pre_median), abs(post_median), 1.0) * 1e-6
        scale = max(
            1.4826 * median_absolute_deviation,
            abs(pre_median) * 0.01,
            relative_noise_floor,
        )
        service, indicator = _metric_identity(str(column))
        deltas.append(
            MetricDelta(
                metric=str(column),
                service=service,
                indicator=indicator,
                pre_median=pre_median,
                post_median=post_median,
                delta=delta,
                robust_effect=abs(delta) / scale,
            )
        )
    return tuple(sorted(deltas, key=lambda item: (-item.robust_effect, item.metric)))


def build_metric_context(
    before: Any,
    after: Any,
    *,
    max_metrics: int = 60,
) -> str:
    """Render the same bounded metric evidence for every treatment."""
    if max_metrics < 1:
        raise ValueError("max_metrics must be positive")
    deltas = compute_metric_deltas(before, after)[:max_metrics]
    if not deltas:
        raise ValueError("no metrics have observations in both windows")
    return "\n".join(delta.render() for delta in deltas)
