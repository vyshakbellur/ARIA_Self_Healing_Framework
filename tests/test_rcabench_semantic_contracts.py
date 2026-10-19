from datetime import UTC, datetime, timedelta

import pytest

from scripts.rcabench_semantic_contracts import evaluator_services, normal_trace_graph, validate_times, windows
from scripts.rcabench_semantic_contracts import pre_fault_service_map, resolve_metric_service
from scripts.rcabench_semantic_contracts import partition_service_metrics, graph_with_metric_candidates


def test_windows_use_utc_epoch_not_display_timezone():
    result = windows(dict(NORMAL_START="0", NORMAL_END="10", ABNORMAL_START="10", ABNORMAL_END="20", TIMEZONE="Asia/Shanghai"))
    assert result["normal"][0] == datetime(1970, 1, 1, tzinfo=UTC)


@pytest.mark.parametrize("start,end", [("10", "9"), ("10", "10"), (True, "20"), ("1.5", "20")])
def test_invalid_windows_rejected(start, end):
    with pytest.raises(ValueError):
        windows(dict(NORMAL_START=start, NORMAL_END=end, ABNORMAL_START="30", ABNORMAL_END="40"))


def test_overlapping_windows_rejected():
    with pytest.raises(ValueError):
        windows(dict(NORMAL_START="0", NORMAL_END="11", ABNORMAL_START="10", ABNORMAL_END="20"))


def test_times_reject_boundary_naive_and_empty():
    start = datetime(2025, 1, 1, tzinfo=UTC)
    bounds = (start, start + timedelta(seconds=10))
    assert validate_times([start], bounds) == 1
    for values in ([], [bounds[1]], [start.replace(tzinfo=None)], [None]):
        with pytest.raises(ValueError):
            validate_times(values, bounds)


def test_labels_explicit_exact_and_multilabel():
    assert evaluator_services({"ground_truth": {"service": ["svc_b", "svc_a", "svc_a"]}}) == ("svc_a", "svc_b")
    assert evaluator_services({"ground_truth": {"service": "svc"}}) == ("svc",)
    for metadata in ({"injection_name": "fault-svc"}, {"ground_truth": {"service": []}}, {"ground_truth": {"service": [" svc"]}}):
        with pytest.raises(ValueError):
            evaluator_services(metadata)


def span(trace, ident, parent, service):
    return dict(time=datetime(2025, 1, 1, tzinfo=UTC), trace_id=trace,
                span_id=ident, parent_span_id=parent, service_name=service)


def test_graph_joins_within_trace_and_keeps_isolated_nodes():
    rows = [span("a", "1", "", "frontend"), span("a", "2", "1", "backend"),
            span("b", "2", "1", "isolated")]
    bounds = (rows[0]["time"], rows[0]["time"] + timedelta(seconds=10))
    result = normal_trace_graph(rows, bounds)
    assert result["edges"] == [("frontend", "backend")]
    assert result["nodes"] == ["backend", "frontend", "isolated"]
    assert result["unresolved_parent_rows"] == 1
    assert "ground_truth" not in result


def test_graph_rejects_duplicate_ids_and_postfault_rows():
    row = span("a", "1", "", "svc")
    bounds = (row["time"], row["time"] + timedelta(seconds=10))
    with pytest.raises(ValueError, match="duplicate"):
        normal_trace_graph([row, row], bounds)
    with pytest.raises(ValueError, match="outside"):
        normal_trace_graph([{**row, "time": bounds[1]}], bounds)


def test_resource_mapping_is_namespace_scoped_and_exact():
    row = {"time": datetime(2025, 1, 1, tzinfo=UTC), "service_name": "svc",
           "attr.k8s.namespace.name": "a", "attr.k8s.pod.name": "pod-random"}
    bounds = (row["time"], row["time"] + timedelta(seconds=10))
    mapping = pre_fault_service_map([row], bounds)
    unnamed = {**row, "service_name": ""}
    assert resolve_metric_service(unnamed, mapping) == {"status": "resource_mapped", "service": "svc"}
    assert resolve_metric_service({**unnamed, "attr.k8s.namespace.name": "b"}, mapping)["status"] == "unresolved"
    assert resolve_metric_service({**unnamed, "attr.k8s.pod.name": "svc-guessed"}, mapping)["status"] == "unresolved"
    with pytest.raises(ValueError):
        pre_fault_service_map([{**row, "time": bounds[1]}], bounds)


def test_resource_conflicts_not_overwritten_and_namespace_metrics_retained():
    row = {"time": datetime(2025, 1, 1, tzinfo=UTC), "service_name": "svc",
           "attr.k8s.namespace.name": "a", "attr.k8s.pod.name": "pod"}
    bounds = (row["time"], row["time"] + timedelta(seconds=10))
    mapping = pre_fault_service_map([row, {**row, "service_name": "other"}], bounds)
    assert resolve_metric_service(row, mapping) == {"status": "ambiguous", "service": None}
    assert resolve_metric_service({"metric": "k8s.namespace.phase", "attr.k8s.namespace.name": "a"}, mapping) == {"status": "unresolved", "service": None}


def test_partition_preserves_rows_and_does_not_mutate_them():
    rows = [{"service_name": "svc", "value": 1}, {"metric": "k8s.namespace.phase", "value": 2}]
    result = partition_service_metrics(rows, {})
    assert len(result["mapped"]) + len(result["audit_only"]) == len(rows)
    assert result["mapped"][0]["row"] is rows[0]
    assert result["audit_only"][0]["row"] is rows[1]
    assert "resolved_service" not in rows[0]


def test_untraced_metric_candidates_do_not_gain_edges():
    graph = {"nodes": ["a", "b"], "edges": [("a", "b")]}
    result = graph_with_metric_candidates(graph, [{"resolved_service": "untraced"}])
    assert result["nodes"] == ["a", "b", "untraced"]
    assert result["edges"] == [("a", "b")]
    assert result["metric_candidates_without_observed_trace_node"] == ["untraced"]
    assert graph["nodes"] == ["a", "b"]
