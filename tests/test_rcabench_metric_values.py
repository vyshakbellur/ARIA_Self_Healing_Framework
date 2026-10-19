from datetime import UTC, datetime

import pytest

from scripts.rcabench_metric_values import prepare_gauge_values
from scripts.rcabench_metric_values import prepare_service_gauges
from datetime import timedelta


def row(value, **attrs):
    return {"time": datetime(2025, 1, 1, tzinfo=UTC), "metric": "queueSize", "value": value, **attrs}


def test_identical_repeat_counted_once_but_originals_retained():
    source = [row(1), row(1)]
    result = prepare_gauge_values(source)
    assert len(result["accepted"]) == 1
    assert result["accepted"][0]["original_rows"] == source
    assert result["accepted"][0]["identical_repeat_count"] == 1


def test_conflicts_are_not_averaged_or_silently_dropped():
    source = [row(1), row(3)]
    result = prepare_gauge_values(source)
    assert result["accepted"] == []
    assert result["audit_only"] == [{"status": "conflicting_repeat", "rows": source}]


@pytest.mark.parametrize("value", [None, True, "1", float("nan"), float("inf"), -float("inf")])
def test_nonfinite_and_nonnumeric_values_retained_for_audit(value):
    result = prepare_gauge_values([row(value)])
    assert not result["accepted"]
    assert result["audit_only"][0]["status"] == "invalid_value"


def test_entity_identity_preserves_types_and_row_order_invariance():
    source = [row(1, state=None), row(2, state="None"), row(3, state=1), row(4, state="1")]
    a, b = prepare_gauge_values(source), prepare_gauge_values(list(reversed(source)))
    assert len(a["accepted"]) == 4
    assert a == b


def test_empty_and_invalid_identity():
    assert prepare_gauge_values([]) == {"accepted": [], "audit_only": []}
    with pytest.raises(ValueError):
        prepare_gauge_values([{**row(1), "metric": ""}])


def test_combined_preprocessing_conserves_all_originals():
    source = [row(1, service_name="svc"), row(1, service_name="svc"),
              row(2, service_name=""), row(3, service_name="conflict"), row(4, service_name="conflict")]
    bounds = (source[0]["time"], source[0]["time"] + timedelta(seconds=10))
    result = prepare_service_gauges(source, {}, bounds)
    assert result["original_rows_accounted_for"] == 5
    assert len(result["accepted"]) == 1
    assert len(result["accepted"][0]["original_rows"]) == 2
    assert sorted(g["status"] for g in result["audit_only"]) == ["conflicting_repeat", "identity_unresolved"]


def test_abnormal_only_service_does_not_expand_candidates():
    source = [row(1, service_name="known"), row(2, service_name="new")]
    bounds = (source[0]["time"], source[0]["time"] + timedelta(seconds=10))
    candidates = frozenset({"known"})
    result = prepare_service_gauges(source, {}, bounds, candidates=candidates)
    assert [g["resolved_service"] for g in result["accepted"]] == ["known"]
    assert result["audit_only"][0]["status"] == "outside_prefault_candidates"
    assert candidates == frozenset({"known"})


def test_invalid_values_do_not_bypass_time_validation():
    source = [row(float("nan"))]
    bounds = (source[0]["time"] + timedelta(seconds=1), source[0]["time"] + timedelta(seconds=10))
    with pytest.raises(ValueError, match="outside"):
        prepare_service_gauges(source, {}, bounds)
