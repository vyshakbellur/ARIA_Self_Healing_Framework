"""Unit tests for counterfactual topology-context controls."""

import pytest

from aria.experiments.context_treatments import ContextTreatment, build_topology_context


@pytest.fixture
def graph():
    return {
        "frontend": {
            "service": "frontend",
            "calls": ["checkout", "catalog"],
            "role": "role text must not enter the treatment",
        },
        "checkout": {"service": "checkout", "calls": ["payment"]},
        "catalog": {"service": "catalog", "calls": []},
        "payment": {"service": "payment", "calls": []},
    }


def test_faithful_context_preserves_nodes_and_edges(graph):
    context = build_topology_context(graph, ContextTreatment.FAITHFUL)
    assert context.nodes == ("catalog", "checkout", "frontend", "payment")
    assert context.edges == (
        ("checkout", "payment"),
        ("frontend", "catalog"),
        ("frontend", "checkout"),
    )


def test_labels_only_preserves_nodes_and_removes_edges(graph):
    context = build_topology_context(graph, ContextTreatment.LABELS_ONLY)
    assert context.nodes == ("catalog", "checkout", "frontend", "payment")
    assert context.edges == ()
    assert "role text" not in context.render()


def test_telemetry_only_withholds_nodes_and_edges(graph):
    context = build_topology_context(graph, ContextTreatment.TELEMETRY_ONLY)
    assert context.nodes == ()
    assert context.edges == ()


def test_reversed_context_reverses_every_edge(graph):
    faithful = build_topology_context(graph, ContextTreatment.FAITHFUL)
    reversed_context = build_topology_context(graph, ContextTreatment.REVERSED)
    assert set(reversed_context.edges) == {(callee, caller) for caller, callee in faithful.edges}


def test_shuffled_context_is_deterministic_and_distinct(graph):
    first = build_topology_context(graph, ContextTreatment.SHUFFLED, seed=42)
    second = build_topology_context(graph, ContextTreatment.SHUFFLED, seed=42)
    faithful = build_topology_context(graph, ContextTreatment.FAITHFUL)
    assert first == second
    assert first.edges != faithful.edges
    assert len(first.edges) == len(faithful.edges)


def test_shuffled_context_preserves_out_degree_and_avoids_self_loops(graph):
    faithful = build_topology_context(graph, ContextTreatment.FAITHFUL)
    shuffled = build_topology_context(graph, ContextTreatment.SHUFFLED, seed=7)

    def out_degrees(edges):
        return {node: sum(caller == node for caller, _ in edges) for node in faithful.nodes}

    def in_degrees(edges):
        return {node: sum(callee == node for _, callee in edges) for node in faithful.nodes}

    assert out_degrees(shuffled.edges) == out_degrees(faithful.edges)
    assert in_degrees(shuffled.edges) == in_degrees(faithful.edges)
    assert all(caller != callee for caller, callee in shuffled.edges)
    assert len(set(shuffled.edges)) == len(shuffled.edges)


def test_shuffled_context_does_not_join_disconnected_components():
    graph = {
        "a": {"calls": ["b", "c"]},
        "b": {"calls": ["d"]},
        "c": {"calls": []},
        "d": {"calls": []},
        "w": {"calls": ["x", "y"]},
        "x": {"calls": ["z"]},
        "y": {"calls": []},
        "z": {"calls": []},
    }
    shuffled = build_topology_context(graph, ContextTreatment.SHUFFLED, seed=8)
    components = ({"a", "b", "c", "d"}, {"w", "x", "y", "z"})
    assert all(
        any(caller in component and callee in component for component in components)
        for caller, callee in shuffled.edges
    )


def test_shuffled_context_preserves_exact_weak_component_partition():
    graph = {
        "a": {"calls": ["b", "c"]},
        "b": {"calls": ["c", "d"]},
        "c": {"calls": ["d"]},
        "d": {"calls": []},
        "isolated": {"calls": []},
    }

    def components(nodes, edges):
        adjacency = {node: set() for node in nodes}
        for caller, callee in edges:
            adjacency[caller].add(callee)
            adjacency[callee].add(caller)
        result = []
        unseen = set(nodes)
        while unseen:
            pending = [min(unseen)]
            component = set()
            while pending:
                node = pending.pop()
                if node in component:
                    continue
                component.add(node)
                pending.extend(adjacency[node] - component)
            unseen -= component
            result.append(frozenset(component))
        return set(result)

    faithful = build_topology_context(graph, ContextTreatment.FAITHFUL)
    expected = components(faithful.nodes, faithful.edges)
    for seed in range(20):
        shuffled = build_topology_context(graph, ContextTreatment.SHUFFLED, seed=seed)
        assert components(shuffled.nodes, shuffled.edges) == expected


def test_single_edge_graph_cannot_claim_a_valid_shuffle():
    graph = {"a": {"calls": ["b"]}, "b": {"calls": []}}
    with pytest.raises(ValueError, match="at least two edges"):
        build_topology_context(graph, ContextTreatment.SHUFFLED)


def test_transformations_do_not_mutate_source_graph(graph):
    original_calls = list(graph["frontend"]["calls"])
    build_topology_context(graph, ContextTreatment.SHUFFLED, seed=3)
    assert graph["frontend"]["calls"] == original_calls


def test_external_callee_is_added_to_node_set():
    graph = {"cart": {"service": "cart", "calls": ["redis"]}}
    context = build_topology_context(graph, ContextTreatment.FAITHFUL)
    assert context.nodes == ("cart", "redis")


def test_one_hop_includes_anchor_predecessors_successors_and_internal_edges(graph):
    context = build_topology_context(graph, ContextTreatment.ONE_HOP, anchor_service="checkout")
    assert context.nodes == ("checkout", "frontend", "payment")
    assert context.edges == (
        ("checkout", "payment"),
        ("frontend", "checkout"),
    )


def test_one_hop_requires_a_known_anchor(graph):
    with pytest.raises(ValueError, match="requires anchor_service"):
        build_topology_context(graph, ContextTreatment.ONE_HOP)
    with pytest.raises(ValueError, match="unknown one-hop anchor"):
        build_topology_context(graph, ContextTreatment.ONE_HOP, anchor_service="missing")


def test_invalid_calls_shape_is_rejected():
    graph = {"frontend": {"calls": "checkout"}}
    with pytest.raises(TypeError, match="must be a sequence"):
        build_topology_context(graph, ContextTreatment.FAITHFUL)


def test_mismatched_graph_key_and_service_label_is_rejected():
    graph = {"frontend": {"service": "checkout", "calls": []}}
    with pytest.raises(ValueError, match="disagrees with service label"):
        build_topology_context(graph, ContextTreatment.FAITHFUL)


def test_empty_callee_is_rejected():
    graph = {"frontend": {"calls": [None]}}
    with pytest.raises(ValueError, match="invalid callee"):
        build_topology_context(graph, ContextTreatment.FAITHFUL)
