from datetime import UTC, datetime, timedelta

import pytest

from scripts.rcabench_gauge_summary import service_series, summarize_gauges


def sample(service, metric, value, second=0):
    return {"resolved_service": service, "row": {"metric": metric, "value": value,
            "time": datetime(2025, 1, 1, tzinfo=UTC) + timedelta(seconds=second)}}


def test_exact_time_aggregation_gives_each_timestamp_one_observation():
    rows = [sample("svc", "m", 0), sample("svc", "m", 10), sample("svc", "m", 100, 1)]
    assert service_series(rows) == {("svc", "m"): [5, 100]}


def test_no_imputation_for_one_sided_series_and_explicit_names():
    a = [sample("svc_under_score", "metric_under_score", 0), sample("svc", "gone", 1)]
    b = [sample("svc_under_score", "metric_under_score", 2), sample("svc", "new", 1)]
    result = summarize_gauges(a, b)
    assert result["normal_only_series"] == [["svc", "gone"]]
    assert result["abnormal_only_series"] == [["svc", "new"]]
    assert result["selected"][0]["service"] == "svc_under_score"
    assert result["selected"][0]["robust_effect"] == 1_000_000


def test_tied_ranking_and_budget_are_order_invariant():
    a = [sample(s, "m", 1) for s in ("z", "a")]
    b = [sample(s, "m", 2) for s in ("z", "a")]
    result = summarize_gauges(a, b, max_metrics=1)
    assert result == summarize_gauges(list(reversed(a)), list(reversed(b)), max_metrics=1)
    assert result["selected"][0]["service"] == "a"
    assert result["omitted_by_budget"] == 1


@pytest.mark.parametrize("budget", [0, -1, True, 1.5])
def test_bad_budget_rejected(budget):
    with pytest.raises(ValueError):
        summarize_gauges([], [], max_metrics=budget)
