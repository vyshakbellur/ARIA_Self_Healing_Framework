"""Deterministic controls for studying topology-context fidelity.

These transformations deliberately operate only on service labels and directed
edges.  Descriptive role text is excluded because it can disclose structural
information independently of the edges under test.
"""

from __future__ import annotations

import hashlib
import json
import random
from collections.abc import Mapping
from dataclasses import dataclass
from enum import Enum


class ContextTreatment(str, Enum):
    """Supported topology-context conditions."""

    TELEMETRY_ONLY = "telemetry_only"
    LABELS_ONLY = "labels_only"
    FAITHFUL = "faithful"
    REVERSED = "reversed"
    SHUFFLED = "shuffled"
    ONE_HOP = "one_hop"


@dataclass(frozen=True)
class TopologyContext:
    """Canonical, immutable representation of a topology treatment."""

    treatment: ContextTreatment
    nodes: tuple[str, ...]
    edges: tuple[tuple[str, str], ...]
    seed: int | None = None
    anchor_service: str | None = None

    def render(self) -> str:
        """Render a stable prompt fragment without adding semantic hints."""
        node_text = ", ".join(self.nodes) if self.nodes else "none"
        lines = [f"Services: {node_text}"]
        if not self.edges:
            lines.append("Dependencies: not provided")
        else:
            lines.append("Dependencies (caller -> callee):")
            lines.extend(f"  {caller} -> {callee}" for caller, callee in self.edges)
        return "\n".join(lines)


def _canonical_topology(
    graph: Mapping[str, Mapping[str, object]],
) -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
    nodes = set()
    edges = set()

    for key, attributes in graph.items():
        caller = str(attributes.get("service", key))
        if caller != str(key):
            raise ValueError(f"graph key {key!r} disagrees with service label {caller!r}")
        nodes.add(caller)
        calls = attributes.get("calls", ())
        if not isinstance(calls, (list, tuple, set)):
            raise TypeError(f"calls for {caller!r} must be a sequence")
        for raw_callee in calls:
            if raw_callee is None or not str(raw_callee).strip():
                raise ValueError(f"invalid callee for {caller!r}: {raw_callee!r}")
            callee = str(raw_callee)
            nodes.add(callee)
            edges.add((caller, callee))

    return tuple(sorted(nodes)), tuple(sorted(edges))


def graph_sha256(graph: Mapping[str, Mapping[str, object]]) -> str:
    """Hash only the canonical node and directed-edge content of a graph."""
    nodes, edges = _canonical_topology(graph)
    body = {"nodes": list(nodes), "edges": [list(edge) for edge in edges]}
    encoded = json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _shuffle_edges(
    nodes: tuple[str, ...],
    edges: tuple[tuple[str, str], ...],
    seed: int,
) -> tuple[tuple[str, str], ...]:
    """Apply directed edge swaps preserving in-degree and out-degree.

    The same seed always produces the same graph.  Self-loops and duplicate
    outgoing edges are forbidden.  The function retries because a sampled graph
    can coincidentally equal the faithful topology.
    """
    if not edges:
        return ()
    if len(edges) < 2:
        raise ValueError("at least two edges are required for a topology shuffle")

    def weak_components(candidate_edges: set[tuple[str, str]]) -> tuple[tuple[str, ...], ...]:
        adjacency = {node: set() for node in nodes}
        for caller, callee in candidate_edges:
            adjacency[caller].add(callee)
            adjacency[callee].add(caller)
        components = []
        visited = set()
        for node in nodes:
            if node in visited:
                continue
            component = set()
            pending = [node]
            while pending:
                current = pending.pop()
                if current in visited:
                    continue
                visited.add(current)
                component.add(current)
                pending.extend(adjacency[current] - visited)
            components.append(tuple(sorted(component)))
        return tuple(sorted(components))

    faithful = set(edges)
    faithful_components = weak_components(faithful)
    component_by_node = {
        node: component_index
        for component_index, component in enumerate(faithful_components)
        for node in component
    }

    rng = random.Random(seed)
    candidate = set(edges)
    successful_swaps = 0
    target_swaps = max(1, len(edges) * 5)

    for _ in range(max(1_000, len(edges) * 100)):
        first, second = rng.sample(sorted(candidate), 2)
        caller_a, callee_a = first
        caller_b, callee_b = second
        if component_by_node[caller_a] != component_by_node[caller_b]:
            continue
        swapped_a = (caller_a, callee_b)
        swapped_b = (caller_b, callee_a)
        if caller_a == caller_b or callee_a == callee_b:
            continue
        if caller_a == callee_b or caller_b == callee_a:
            continue
        remaining = candidate - {first, second}
        if swapped_a in remaining or swapped_b in remaining:
            continue
        candidate = remaining | {swapped_a, swapped_b}
        successful_swaps += 1
        if (
            successful_swaps >= target_swaps
            and candidate != faithful
            and weak_components(candidate) == faithful_components
        ):
            return tuple(sorted(candidate))

    raise ValueError("could not construct a distinct shuffled topology")


def _one_hop(
    nodes: tuple[str, ...],
    edges: tuple[tuple[str, str], ...],
    anchor_service: str | None,
) -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
    if not anchor_service:
        raise ValueError("one-hop topology requires anchor_service")
    if anchor_service not in nodes:
        raise ValueError(f"unknown one-hop anchor service: {anchor_service!r}")
    selected_nodes = {anchor_service}
    for caller, callee in edges:
        if caller == anchor_service or callee == anchor_service:
            selected_nodes.update((caller, callee))
    selected_edges = tuple(
        sorted(
            (caller, callee)
            for caller, callee in edges
            if caller in selected_nodes and callee in selected_nodes
        )
    )
    return tuple(sorted(selected_nodes)), selected_edges


def build_topology_context(
    graph: Mapping[str, Mapping[str, object]],
    treatment: ContextTreatment | str,
    *,
    seed: int = 0,
    anchor_service: str | None = None,
) -> TopologyContext:
    """Create a deterministic experimental topology condition."""
    selected = ContextTreatment(treatment)
    nodes, faithful_edges = _canonical_topology(graph)

    if selected is ContextTreatment.TELEMETRY_ONLY:
        nodes = ()
        edges = ()
        treatment_seed = None
    elif selected is ContextTreatment.LABELS_ONLY:
        edges = ()
        treatment_seed = None
    elif selected is ContextTreatment.FAITHFUL:
        edges = faithful_edges
        treatment_seed = None
    elif selected is ContextTreatment.REVERSED:
        edges = tuple(sorted((callee, caller) for caller, callee in faithful_edges))
        treatment_seed = None
    elif selected is ContextTreatment.SHUFFLED:
        edges = _shuffle_edges(nodes, faithful_edges, seed)
        treatment_seed = seed
    else:
        nodes, edges = _one_hop(nodes, faithful_edges, anchor_service)
        treatment_seed = None

    return TopologyContext(
        treatment=selected,
        nodes=nodes,
        edges=edges,
        seed=treatment_seed,
        anchor_service=(anchor_service if selected is ContextTreatment.ONE_HOP else None),
    )
