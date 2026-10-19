import json
from pathlib import Path

import pandas as pd
import pytest

from aria.benchmark.manifest import case_from_index_row
from aria.benchmark.rcaeval_io import split_metrics_at_injection, validate_case_telemetry

FIXTURE = Path(__file__).parent / "fixtures" / "rcaeval_cases_sample.json"


def fixture_case(index=0):
    rows = json.loads(FIXTURE.read_text(encoding="utf-8"))
    return case_from_index_row(rows[index])


def metric_frame(case, times=None):
    times = times or [case.inject_time - 1, case.inject_time, case.inject_time + 1]
    values = {"time": times}
    values.update({f"service_metric_{i}": [float(i)] * len(times) for i in range(case.n_metrics)})
    return pd.DataFrame(values)


def test_metric_only_case_validates_without_fabricated_modalities():
    case = fixture_case(0)
    telemetry = validate_case_telemetry(case, metric_frame(case), None, None)

    assert telemetry.logs is None
    assert telemetry.traces is None


def test_multimodal_case_validates_expected_row_counts():
    case = fixture_case(3)
    logs = pd.DataFrame(index=range(case.n_logs))
    traces = pd.DataFrame(index=range(case.n_traces))

    telemetry = validate_case_telemetry(case, metric_frame(case), logs, traces)

    assert len(telemetry.logs) == case.n_logs
    assert len(telemetry.traces) == case.n_traces


@pytest.mark.parametrize(
    ("mutator", "message"),
    [
        (lambda frame, case: frame.drop(columns="time"), "no time column"),
        (lambda frame, case: frame.iloc[0:0], "empty"),
        (
            lambda frame, case: frame.assign(
                time=[case.inject_time, case.inject_time - 1, case.inject_time + 1]
            ),
            "not unique and sorted",
        ),
        (
            lambda frame, case: frame.assign(
                time=[case.inject_time - 3, case.inject_time - 2, case.inject_time - 1]
            ),
            "injection time is outside",
        ),
        (lambda frame, case: frame.drop(columns=frame.columns[-1]), "metric count mismatch"),
    ],
)
def test_invalid_metric_contracts_fail_closed(mutator, message):
    case = fixture_case(0)
    with pytest.raises(ValueError, match=message):
        validate_case_telemetry(case, mutator(metric_frame(case), case), None, None)


def test_missing_expected_modality_fails_closed():
    case = fixture_case(3)
    with pytest.raises(ValueError, match="log availability mismatch"):
        validate_case_telemetry(
            case,
            metric_frame(case),
            None,
            pd.DataFrame(index=range(case.n_traces)),
        )


def test_split_uses_injection_time_without_window_leakage():
    frame = pd.DataFrame({"time": [90, 99, 100, 101, 110], "metric": [1, 2, 3, 4, 5]})
    before, after = split_metrics_at_injection(frame, 100, pre_seconds=10, post_seconds=10)

    assert before["time"].tolist() == [90, 99]
    assert after["time"].tolist() == [100, 101]
    assert set(before.index).isdisjoint(after.index)


def test_split_rejects_empty_or_invalid_windows():
    frame = pd.DataFrame({"time": [100, 101], "metric": [1, 2]})
    with pytest.raises(ValueError, match="must both be non-empty"):
        split_metrics_at_injection(frame, 100)
    with pytest.raises(ValueError, match="must be positive"):
        split_metrics_at_injection(frame, 100, pre_seconds=0)
