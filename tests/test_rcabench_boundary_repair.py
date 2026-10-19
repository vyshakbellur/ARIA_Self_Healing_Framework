import copy
import json
from datetime import UTC, datetime

import pytest

from scripts.rcabench_semantic_contracts import (
    exact_trace_duplicates, normal_trace_graph, partition_end_boundary,
)
from scripts.audit_rcabench_population import audit_case, safe_audit_case
from tests.test_rcabench_population_audit import fixture, parquet


def time(value):
    return datetime.fromtimestamp(value, UTC)


def span(span_id="a", parent="", service="svc", at=1, **extra):
    return dict(time=time(at), trace_id="t", span_id=span_id,
                parent_span_id=parent, service_name=service, **extra)


def test_start_included_end_audited_without_mutating_originals():
    rows = [span(at=0), span(at=10)]
    prior = copy.deepcopy(rows)
    result = partition_end_boundary(rows, (time(0), time(10)))
    assert result["inside"] == rows[:1]
    assert result["exact_end_audit"] == rows[1:]
    assert result["original_rows"] == 2
    assert result["inside"][0] is rows[0]
    assert rows == prior


@pytest.mark.parametrize("value", [time(-1), time(11), datetime(2026, 1, 1), None])
def test_nonboundary_violations_fail(value):
    with pytest.raises(ValueError):
        partition_end_boundary([dict(time=value)], (time(0), time(10)))


@pytest.mark.parametrize("rows", [[], [span(at=10)]])
def test_no_inside_evidence_fails(rows):
    with pytest.raises(ValueError, match="empty"):
        partition_end_boundary(rows, (time(0), time(10)))


def test_exact_spans_preserve_edges_without_inflating_roots():
    root = span(attributes={"items": [1, "x", None]})
    child = span("b", "a", "other")
    result = exact_trace_duplicates([root, copy.deepcopy(root), child, copy.deepcopy(child)])
    graph = normal_trace_graph(result["unique"], (time(0), time(10)))
    assert graph["edges"] == [("svc", "other")]
    assert graph["root_span_rows"] == 1
    assert graph["span_rows"] == 2
    assert result["original_rows"] == 4
    assert result["duplicate_extra_rows"] == 2
    assert [g["original_rows"] for g in result["duplicate_groups"]] == [2, 2]


@pytest.mark.parametrize("field,value", [("service_name", "other"), ("parent_span_id", "z"),
                                         ("duration", 2), ("duration", True)])
def test_nonidentical_duplicate_rejected_even_if_only_metadata_changes(field, value):
    original = span(duration=1)
    with pytest.raises(ValueError, match="conflicting duplicate"):
        exact_trace_duplicates([original, {**original, field: value}])


def test_integration_conservation_and_boundary_never_creates_candidate():
    contents = fixture()
    contents["normal_traces.parquet"] = parquet([span(), span(), span("b", service="boundary-only", at=10)])
    contents["normal_metrics.parquet"] = parquet([
        dict(time=time(1), service_name="svc", metric="cpu", value=1.0),
        dict(time=time(10), service_name="boundary-only", metric="cpu", value=99.0)])
    contents["abnormal_metrics.parquet"] = parquet([
        dict(time=time(11), service_name="svc", metric="cpu", value=2.0),
        dict(time=time(20), service_name="svc", metric="cpu", value=99.0)])
    report = audit_case(contents)
    assert report["candidate_count"] == 1
    assert report["trace_coverage"]["rows"] == 3
    assert report["trace_coverage"]["unique_span_rows"] == 1
    assert report["trace_coverage"]["exact_end_boundary_rows"] == 1
    assert report["trace_coverage"]["exact_duplicate_extra_rows"] == 1
    for phase in ("normal", "abnormal"):
        coverage = report["coverage"][phase]
        assert coverage["rows"] == coverage["accounted_original_rows"] == 2
        assert coverage["accepted_original_rows"] == 1
        assert coverage["audit_rows_by_reason"]["exact_end_boundary"] == 1
    assert report["evaluation_ready"] is False
    assert "secret-label" not in json.dumps(report)


def test_audit_checks_full_exported_fields_not_just_graph_projection():
    contents = fixture()
    contents["normal_traces.parquet"] = parquet([span(duration=1), span(duration=2)])
    report = safe_audit_case(contents)
    assert report["state"] == "contract_error"
    assert "conflicting duplicate" in report["error"]
