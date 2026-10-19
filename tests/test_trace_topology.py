import pandas as pd
import pytest

from aria.experiments.trace_topology import TraceCase, derive_trace_topology

MANIFEST_HASH = "a" * 64


def trace_frame(edges, *, before=True):
    rows = []
    for index, (caller, callee) in enumerate(edges):
        trace_id = f"trace-{index}"
        parent_id = f"parent-{index}"
        rows.extend(
            [
                {
                    "traceID": trace_id,
                    "spanID": parent_id,
                    "parentSpanID": "root",
                    "serviceName": caller,
                    "startTimeMillis": 50_000 if before else 101_000,
                },
                {
                    "traceID": trace_id,
                    "spanID": f"child-{index}",
                    "parentSpanID": parent_id,
                    "serviceName": callee,
                    "startTimeMillis": 50_100 if before else 101_100,
                },
            ]
        )
    return pd.DataFrame(rows)


def test_topology_uses_only_pre_fault_parent_child_spans_and_aliases():
    first = trace_frame([("frontendservice", "cart"), ("cart", "redis")])
    after = trace_frame([("malicious", "leak")], before=False)
    frame = pd.concat([first, after], ignore_index=True)
    topology = derive_trace_topology(
        [
            TraceCase("case-1", 100, frame),
            TraceCase("case-2", 100, first),
        ],
        system="ob",
        manifest_sha256=MANIFEST_HASH,
        aliases={"frontendservice": "frontend"},
        minimum_cases_per_edge=2,
    )

    assert topology.nodes == ("cart", "frontend", "redis")
    assert topology.trace_observed_nodes == topology.nodes
    assert topology.graph() == {
        "cart": {"calls": ["redis"]},
        "frontend": {"calls": ["cart"]},
        "redis": {"calls": []},
    }
    assert "malicious" not in topology.nodes
    assert all(edge.calibration_cases == 2 for edge in topology.edges)
    assert all(edge.unique_traces == 2 for edge in topology.edges)
    assert len(topology.topology_sha256) == 64
    assert len(topology.candidate_nodes_sha256) == 64


def test_guard_band_excludes_spans_immediately_before_injection():
    stable = trace_frame([("a", "b")])
    near_injection = trace_frame([("leak", "target")])
    near_injection["startTimeMillis"] = [75_000, 75_100]
    topology = derive_trace_topology(
        [TraceCase("case", 100, pd.concat([stable, near_injection]))],
        system="x",
        manifest_sha256=MANIFEST_HASH,
        minimum_cases_per_edge=1,
    )
    assert topology.nodes == ("a", "b")
    assert [(edge.caller, edge.callee) for edge in topology.edges] == [("a", "b")]


def test_canonical_nodes_include_unobserved_services_and_reject_unknown_trace_labels():
    topology = derive_trace_topology(
        [TraceCase("case", 100, trace_frame([("a", "b")]))],
        system="x",
        manifest_sha256=MANIFEST_HASH,
        canonical_nodes=("a", "b", "unobserved"),
        minimum_cases_per_edge=1,
    )
    assert topology.nodes == ("a", "b", "unobserved")
    assert topology.graph()["unobserved"] == {"calls": []}

    with pytest.raises(ValueError, match="outside canonical_nodes"):
        derive_trace_topology(
            [TraceCase("case", 100, trace_frame([("a", "unknown")]))],
            system="x",
            manifest_sha256=MANIFEST_HASH,
            canonical_nodes=("a", "b"),
            minimum_cases_per_edge=1,
        )


def test_duplicate_span_rows_do_not_inflate_evidence():
    frame = trace_frame([("a", "b")])
    topology = derive_trace_topology(
        [TraceCase("case", 100, pd.concat([frame, frame], ignore_index=True))],
        system="x",
        manifest_sha256=MANIFEST_HASH,
        minimum_cases_per_edge=1,
    )
    assert topology.edges[0].parent_child_spans == 1
    assert topology.edges[0].unique_traces == 1


def test_alias_contracts_fail_closed():
    case = TraceCase("case", 100, trace_frame([("raw", "b")]))
    with pytest.raises(ValueError, match="alias target"):
        derive_trace_topology(
            [case],
            system="x",
            manifest_sha256=MANIFEST_HASH,
            canonical_nodes=("a", "b"),
            aliases={"raw": "missing"},
        )
    with pytest.raises(ValueError, match="chains and cycles"):
        derive_trace_topology(
            [case],
            system="x",
            manifest_sha256=MANIFEST_HASH,
            canonical_nodes=("a", "b"),
            aliases={"raw": "a", "a": "b"},
        )


def test_edge_threshold_removes_one_case_observations():
    topology = derive_trace_topology(
        [
            TraceCase("case-1", 100, trace_frame([("a", "b"), ("x", "y")])),
            TraceCase("case-2", 100, trace_frame([("a", "b")])),
        ],
        system="system",
        manifest_sha256=MANIFEST_HASH,
        minimum_cases_per_edge=2,
    )
    assert [(edge.caller, edge.callee) for edge in topology.edges] == [("a", "b")]


def test_derivation_is_independent_of_case_order():
    cases = [
        TraceCase("case-2", 100, trace_frame([("a", "b")])),
        TraceCase("case-1", 100, trace_frame([("a", "b")])),
    ]
    forward = derive_trace_topology(
        cases, system="x", manifest_sha256=MANIFEST_HASH
    )
    reverse = derive_trace_topology(
        reversed(cases), system="x", manifest_sha256=MANIFEST_HASH
    )
    assert forward == reverse


def test_invalid_trace_contracts_fail_closed():
    case = TraceCase("case", 100, trace_frame([("a", "b")]).drop(columns="spanID"))
    with pytest.raises(ValueError, match="missing columns"):
        derive_trace_topology([case], system="x", manifest_sha256=MANIFEST_HASH)


def test_post_fault_only_trace_is_rejected():
    case = TraceCase("case", 100, trace_frame([("a", "b")], before=False))
    with pytest.raises(ValueError, match="no pre-fault spans"):
        derive_trace_topology([case], system="x", manifest_sha256=MANIFEST_HASH)
