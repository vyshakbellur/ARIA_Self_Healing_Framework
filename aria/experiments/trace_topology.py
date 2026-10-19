"""Derive a frozen observed service topology from pre-fault RCAEval traces."""

from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import asdict, dataclass
from typing import Any

TRACE_TOPOLOGY_SCHEMA_VERSION = "aria.trace-topology/v2"
_TRACE_COLUMNS = {
    "traceID",
    "spanID",
    "parentSpanID",
    "serviceName",
    "startTimeMillis",
}


def _sha256(value: object) -> str:
    encoded = json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


@dataclass(frozen=True)
class TraceCase:
    """One calibration case and its canonical injection boundary."""

    case_id: str
    inject_time: int
    traces: Any


@dataclass(frozen=True)
class EdgeEvidence:
    caller: str
    callee: str
    calibration_cases: int
    unique_traces: int
    parent_child_spans: int


@dataclass(frozen=True)
class TraceTopology:
    """Content-addressed topology plus edge-level observational evidence."""

    schema_version: str
    system: str
    manifest_sha256: str
    calibration_selection_sha256: str
    calibration_case_ids: tuple[str, ...]
    aliases: tuple[tuple[str, str], ...]
    window_start_seconds_before_injection: int
    guard_seconds_before_injection: int
    minimum_cases_per_edge: int
    candidate_nodes_sha256: str
    trace_observed_nodes: tuple[str, ...]
    nodes: tuple[str, ...]
    edges: tuple[EdgeEvidence, ...]
    topology_sha256: str

    def graph(self) -> dict[str, dict[str, list[str]]]:
        return {
            node: {
                "calls": [
                    edge.callee for edge in self.edges if edge.caller == node
                ]
            }
            for node in self.nodes
        }

    def to_dict(self) -> dict[str, object]:
        value = asdict(self)
        value["aliases"] = [list(alias) for alias in self.aliases]
        value["calibration_case_ids"] = list(self.calibration_case_ids)
        value["trace_observed_nodes"] = list(self.trace_observed_nodes)
        value["nodes"] = list(self.nodes)
        value["edges"] = [asdict(edge) for edge in self.edges]
        return value


def _normalize_service(value: object, aliases: Mapping[str, str]) -> str:
    service = str(value).strip().lower()
    if not service:
        raise ValueError("trace contains an empty service name")
    return aliases.get(service, service)


def _extract_case_edges(
    case: TraceCase,
    aliases: Mapping[str, str],
    *,
    window_start_seconds_before_injection: int,
    guard_seconds_before_injection: int,
) -> tuple[set[str], Counter[tuple[str, str]], dict[tuple[str, str], set[str]]]:
    frame = case.traces
    missing = _TRACE_COLUMNS - set(frame.columns)
    if missing:
        raise ValueError(f"trace case {case.case_id!r} is missing columns: {sorted(missing)}")
    inject_millis = case.inject_time * 1000
    before = frame[
        (
            frame["startTimeMillis"]
            >= inject_millis - window_start_seconds_before_injection * 1000
        )
        & (
            frame["startTimeMillis"]
            < inject_millis - guard_seconds_before_injection * 1000
        )
    ]
    if before.empty:
        raise ValueError(f"trace case {case.case_id!r} has no pre-fault spans")

    identities = before[["traceID", "spanID", "serviceName"]].drop_duplicates()
    ambiguity = identities.duplicated(["traceID", "spanID"], keep=False)
    if ambiguity.any():
        raise ValueError(f"trace case {case.case_id!r} has ambiguous span identities")
    spans = before.drop_duplicates(["traceID", "spanID"])
    parents = identities.rename(
        columns={"spanID": "parentSpanID", "serviceName": "parentService"}
    )
    joined = spans.merge(
        parents[["traceID", "parentSpanID", "parentService"]],
        on=["traceID", "parentSpanID"],
        how="inner",
    )
    nodes = {
        _normalize_service(service, aliases)
        for service in before["serviceName"].dropna().unique()
    }
    counts = Counter()
    traces_by_edge: dict[tuple[str, str], set[str]] = defaultdict(set)
    for trace_id, parent, child in joined[
        ["traceID", "parentService", "serviceName"]
    ].itertuples(
        index=False, name=None
    ):
        caller = _normalize_service(parent, aliases)
        callee = _normalize_service(child, aliases)
        if caller != callee:
            counts[(caller, callee)] += 1
            traces_by_edge[(caller, callee)].add(str(trace_id))
    return nodes, counts, traces_by_edge


def derive_trace_topology(
    cases: Iterable[TraceCase],
    *,
    system: str,
    manifest_sha256: str,
    calibration_selection_sha256: str | None = None,
    aliases: Mapping[str, str] | None = None,
    canonical_nodes: Iterable[str] | None = None,
    window_start_seconds_before_injection: int = 300,
    guard_seconds_before_injection: int = 30,
    minimum_cases_per_edge: int = 2,
) -> TraceTopology:
    """Aggregate parent/child evidence across frozen pre-fault calibration cases."""
    if len(manifest_sha256) != 64:
        raise ValueError("manifest_sha256 must be a SHA-256 digest")
    if calibration_selection_sha256 is not None and len(calibration_selection_sha256) != 64:
        raise ValueError("calibration_selection_sha256 must be a SHA-256 digest")
    if minimum_cases_per_edge < 1:
        raise ValueError("minimum_cases_per_edge must be positive")
    if window_start_seconds_before_injection <= guard_seconds_before_injection:
        raise ValueError("trace window must begin before its injection guard band")
    if guard_seconds_before_injection < 0:
        raise ValueError("guard_seconds_before_injection cannot be negative")
    normalized_aliases = {
        str(source).strip().lower(): str(target).strip().lower()
        for source, target in (aliases or {}).items()
    }
    if any(
        not source or not target or source == target
        for source, target in normalized_aliases.items()
    ):
        raise ValueError("trace aliases must have distinct non-empty source and target names")
    if set(normalized_aliases.values()) & set(normalized_aliases):
        raise ValueError("trace alias chains and cycles are not allowed")
    frozen_nodes = {
        _normalize_service(node, normalized_aliases) for node in (canonical_nodes or ())
    }
    if frozen_nodes and not set(normalized_aliases.values()) <= frozen_nodes:
        raise ValueError("every trace alias target must be a canonical node")
    all_nodes = set(frozen_nodes)
    observed_nodes = set()
    edge_spans = Counter()
    edge_traces: dict[tuple[str, str], set[tuple[str, str]]] = defaultdict(set)
    edge_cases: dict[tuple[str, str], set[str]] = defaultdict(set)
    case_ids = []
    seen_case_ids = set()
    for case in cases:
        if case.case_id in seen_case_ids:
            raise ValueError("trace calibration cases must be non-empty and unique")
        seen_case_ids.add(case.case_id)
        case_ids.append(case.case_id)
        nodes, counts, traces_by_edge = _extract_case_edges(
            case,
            normalized_aliases,
            window_start_seconds_before_injection=window_start_seconds_before_injection,
            guard_seconds_before_injection=guard_seconds_before_injection,
        )
        if frozen_nodes and not nodes <= frozen_nodes:
            raise ValueError(
                f"trace case {case.case_id!r} contains services outside canonical_nodes: "
                f"{sorted(nodes - frozen_nodes)}"
            )
        all_nodes.update(nodes)
        observed_nodes.update(nodes)
        for edge, count in counts.items():
            edge_spans[edge] += count
            edge_cases[edge].add(case.case_id)
            edge_traces[edge].update(
                (case.case_id, trace_id) for trace_id in traces_by_edge[edge]
            )
    if not case_ids:
        raise ValueError("trace calibration cases must be non-empty and unique")
    case_ids.sort()
    computed_selection_sha256 = _sha256(
        {
            "schema_version": "aria.trace-calibration-selection/v1",
            "manifest_sha256": manifest_sha256,
            "case_ids": case_ids,
        }
    )
    if (
        calibration_selection_sha256 is not None
        and calibration_selection_sha256 != computed_selection_sha256
    ):
        raise ValueError("calibration case IDs do not match calibration_selection_sha256")
    selection_sha256 = computed_selection_sha256

    evidence = tuple(
        EdgeEvidence(
            caller=caller,
            callee=callee,
            calibration_cases=len(edge_cases[(caller, callee)]),
            unique_traces=len(edge_traces[(caller, callee)]),
            parent_child_spans=edge_spans[(caller, callee)],
        )
        for caller, callee in sorted(edge_spans)
        if len(edge_cases[(caller, callee)]) >= minimum_cases_per_edge
    )
    if not evidence:
        raise ValueError("no trace edges satisfy the evidence threshold")
    nodes = tuple(sorted(all_nodes))
    candidate_nodes_sha256 = _sha256(list(nodes))
    body = {
        "schema_version": TRACE_TOPOLOGY_SCHEMA_VERSION,
        "system": system,
        "manifest_sha256": manifest_sha256,
        "calibration_selection_sha256": selection_sha256,
        "calibration_case_ids": case_ids,
        "aliases": sorted(normalized_aliases.items()),
        "window_start_seconds_before_injection": window_start_seconds_before_injection,
        "guard_seconds_before_injection": guard_seconds_before_injection,
        "minimum_cases_per_edge": minimum_cases_per_edge,
        "candidate_nodes_sha256": candidate_nodes_sha256,
        "trace_observed_nodes": sorted(observed_nodes),
        "nodes": list(nodes),
        "edges": [asdict(edge) for edge in evidence],
    }
    return TraceTopology(
        schema_version=TRACE_TOPOLOGY_SCHEMA_VERSION,
        system=system,
        manifest_sha256=manifest_sha256,
        calibration_selection_sha256=selection_sha256,
        calibration_case_ids=tuple(case_ids),
        aliases=tuple(sorted(normalized_aliases.items())),
        window_start_seconds_before_injection=window_start_seconds_before_injection,
        guard_seconds_before_injection=guard_seconds_before_injection,
        minimum_cases_per_edge=minimum_cases_per_edge,
        candidate_nodes_sha256=candidate_nodes_sha256,
        trace_observed_nodes=tuple(sorted(observed_nodes)),
        nodes=nodes,
        edges=evidence,
        topology_sha256=_sha256(body),
    )
