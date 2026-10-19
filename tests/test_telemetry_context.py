import math

import pandas as pd
import pytest

from aria.experiments.telemetry_context import (
    build_metric_context,
    compute_metric_deltas,
    filter_metric_frame,
)


def frames():
    before = pd.DataFrame(
        {
            "time": [1, 2, 3],
            "cart_cpu": [1.0, 2.0, 3.0],
            "checkout_latency-90": [10.0, 10.0, 10.0],
            "missing_mem": [math.nan, math.nan, math.nan],
        }
    )
    after = pd.DataFrame(
        {
            "time": [4, 5, 6],
            "cart_cpu": [2.0, 3.0, 4.0],
            "checkout_latency-90": [20.0, 20.0, 20.0],
            "missing_mem": [1.0, 2.0, 3.0],
        }
    )
    return before, after


def test_metric_deltas_are_ranked_and_do_not_impute_missing_series():
    before, after = frames()
    deltas = compute_metric_deltas(before, after)

    assert [delta.metric for delta in deltas] == [
        "checkout_latency-90",
        "cart_cpu",
    ]
    assert deltas[0].service == "checkout"
    assert deltas[0].indicator == "latency-90"
    assert deltas[0].delta == 10.0


def test_rendering_is_deterministic_across_column_order():
    before, after = frames()
    expected = build_metric_context(before, after)

    reordered = build_metric_context(before[before.columns[::-1]], after[after.columns[::-1]])
    assert reordered == expected
    assert "nan" not in expected.lower()


def test_context_respects_metric_budget():
    before, after = frames()
    context = build_metric_context(before, after, max_metrics=1)
    assert len(context.splitlines()) == 1
    assert context.startswith("checkout_latency-90:")


def test_invalid_frame_contracts_fail_closed():
    before, after = frames()
    with pytest.raises(ValueError, match="time column"):
        compute_metric_deltas(before.drop(columns="time"), after)
    with pytest.raises(ValueError, match="identical columns"):
        compute_metric_deltas(before.drop(columns="cart_cpu"), after)
    with pytest.raises(ValueError, match="must be positive"):
        build_metric_context(before, after, max_metrics=0)


def test_zero_baseline_float_noise_does_not_receive_an_extreme_effect():
    before = pd.DataFrame({"time": [1, 2, 3], "quiet_error": [0.0, 0.0, 0.0]})
    after = pd.DataFrame({"time": [4, 5, 6], "quiet_error": [1e-10, 1e-10, 1e-10]})
    delta = compute_metric_deltas(before, after)[0]
    assert delta.robust_effect == pytest.approx(1e-4)


def test_metric_filter_uses_only_frozen_exact_service_names():
    frame = pd.DataFrame(
        {
            "time": [1],
            "cart_cpu": [1.0],
            "cart-shadow_cpu": [2.0],
            "foreign_mem": [3.0],
        }
    )
    filtered, excluded = filter_metric_frame(frame, {"cart"})
    assert filtered.columns.tolist() == ["time", "cart_cpu"]
    assert excluded == ("cart-shadow_cpu", "foreign_mem")
