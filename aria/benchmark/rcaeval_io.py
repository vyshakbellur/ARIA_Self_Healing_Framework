"""Thin, version-checked access to official RCAEval telemetry readers."""

from __future__ import annotations

from dataclasses import dataclass
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any

from aria.benchmark.manifest import CaseRecord

SUPPORTED_RCAEVAL_VERSION = "1.6.0"


@dataclass(frozen=True)
class CaseTelemetry:
    """Telemetry returned by the official readers for one frozen case."""

    metrics: Any
    logs: Any | None
    traces: Any | None


def installed_rcaeval_version() -> str:
    """Return the installed package version or fail with an actionable error."""
    try:
        return version("RCAEval")
    except PackageNotFoundError as error:  # pragma: no cover - environment-specific
        raise RuntimeError("RCAEval is not installed; install the benchmark extra") from error


def require_supported_rcaeval() -> None:
    """Refuse silently incompatible reader versions."""
    installed = installed_rcaeval_version()
    if installed != SUPPORTED_RCAEVAL_VERSION:
        raise RuntimeError(
            f"RCAEval {installed} is installed; ARIA requires RCAEval {SUPPORTED_RCAEVAL_VERSION}"
        )


def validate_case_telemetry(
    case: CaseRecord,
    metrics: Any,
    logs: Any | None,
    traces: Any | None,
) -> CaseTelemetry:
    """Validate official reader output against canonical index metadata."""
    if "time" not in metrics.columns:
        raise ValueError(f"metrics for {case.case_id!r} have no time column")
    if metrics.empty:
        raise ValueError(f"metrics for {case.case_id!r} are empty")
    times = metrics["time"]
    if not times.is_monotonic_increasing or times.duplicated().any():
        raise ValueError(f"metric timestamps for {case.case_id!r} are not unique and sorted")
    if not (int(times.iloc[0]) <= case.inject_time <= int(times.iloc[-1])):
        raise ValueError(f"injection time is outside metrics for {case.case_id!r}")
    if len(metrics.columns) - 1 != case.n_metrics:
        raise ValueError(
            f"metric count mismatch for {case.case_id!r}: "
            f"read {len(metrics.columns) - 1}, expected {case.n_metrics}"
        )

    expected_logs = "logs" in case.modalities
    expected_traces = "traces" in case.modalities
    if (logs is not None) != expected_logs:
        raise ValueError(f"log availability mismatch for {case.case_id!r}")
    if (traces is not None) != expected_traces:
        raise ValueError(f"trace availability mismatch for {case.case_id!r}")
    if logs is not None and len(logs) != case.n_logs:
        raise ValueError(f"log count mismatch for {case.case_id!r}")
    if traces is not None and len(traces) != case.n_traces:
        raise ValueError(f"trace count mismatch for {case.case_id!r}")

    return CaseTelemetry(metrics=metrics, logs=logs, traces=traces)


def read_case_telemetry(case_dir: str | Path, case: CaseRecord) -> CaseTelemetry:
    """Read one case exclusively through the pinned official RCAEval API."""
    require_supported_rcaeval()
    from RCAEval.utility import read_logs, read_metrics, read_traces

    directory = Path(case_dir)
    if directory.name != case.case_id:
        raise ValueError(
            f"case directory {directory.name!r} does not match manifest ID {case.case_id!r}"
        )
    metrics = read_metrics(directory)
    logs = read_logs(directory)
    traces = read_traces(directory)
    return validate_case_telemetry(case, metrics, logs, traces)


def split_metrics_at_injection(
    metrics: Any,
    inject_time: int,
    *,
    pre_seconds: int = 600,
    post_seconds: int = 600,
) -> tuple[Any, Any]:
    """Create non-overlapping pre/post windows anchored on canonical injection time."""
    if pre_seconds <= 0 or post_seconds <= 0:
        raise ValueError("pre_seconds and post_seconds must be positive")
    if "time" not in metrics.columns:
        raise ValueError("metrics have no time column")
    before = metrics[
        (metrics["time"] >= inject_time - pre_seconds) & (metrics["time"] < inject_time)
    ].copy()
    after = metrics[
        (metrics["time"] >= inject_time) & (metrics["time"] < inject_time + post_seconds)
    ].copy()
    if before.empty or after.empty:
        raise ValueError("injection-aligned metric windows must both be non-empty")
    return before, after
