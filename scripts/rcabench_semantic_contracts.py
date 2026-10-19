"""Development contracts, not an evaluation-ready RCAbench adapter.

Ground truth has a separate evaluator-only entry point. Telemetry and topology
functions neither accept injection metadata nor infer labels from case names.
Windows are half-open UTC intervals; no missing-value imputation is performed.
"""
from collections import Counter
from datetime import UTC, datetime
import math
import struct


RESOURCE_FIELDS = ("attr.k8s.pod.name", "attr.k8s.replicaset.name",
                   "attr.k8s.deployment.name", "attr.k8s.statefulset.name")


def resource_keys(row):
    namespace = row.get("attr.k8s.namespace.name")
    if not isinstance(namespace, str) or not namespace:
        return ()
    return tuple((namespace, field, row[field]) for field in RESOURCE_FIELDS
                 if isinstance(row.get(field), str) and row[field])


def pre_fault_service_map(rows, normal_bounds):
    """Learn exact namespace/resource associations only from normal telemetry.

    Container names are not unique resource identities and are deliberately not
    used. Conflicting associations remain sets, never last-write-wins labels.
    """
    rows = list(rows)
    validate_times((r["time"] for r in rows), normal_bounds)
    mapping = {}
    for row in rows:
        service = row.get("service_name")
        if not isinstance(service, str) or not service:
            continue
        for key in resource_keys(row):
            mapping.setdefault(key, set()).add(service)
    return {key: frozenset(values) for key, values in mapping.items()}


def resolve_metric_service(row, mapping):
    """Return an auditable status; never discard unresolved infrastructure rows."""
    candidates = set().union(*(mapping.get(key, ()) for key in resource_keys(row)))
    explicit = row.get("service_name")
    if isinstance(explicit, str) and explicit:
        candidates.add(explicit)
    if len(candidates) > 1:
        return {"status": "ambiguous", "service": None}
    if candidates:
        return {"status": "explicit" if explicit else "resource_mapped",
                "service": next(iter(candidates))}
    return {"status": "unresolved", "service": None}


def partition_service_metrics(rows, mapping):
    """Keep every row: mapped input versus audit-only unresolved/ambiguous rows."""
    mapped, audit = [], []
    for row in rows:
        identity = resolve_metric_service(row, mapping)
        if identity["service"] is not None:
            mapped.append({"row": row, "resolved_service": identity["service"],
                           "identity_status": identity["status"]})
        else:
            audit.append({"row": row, "identity_status": identity["status"]})
    return {"mapped": mapped, "audit_only": audit}


def graph_with_metric_candidates(graph, normal_mapped_rows):
    """Add normal-metric candidates without inventing any dependency edges."""
    services = {r["resolved_service"] for r in normal_mapped_rows}
    observed = set(graph["nodes"])
    return {**graph, "nodes": sorted(observed | services),
            "metric_candidates_without_observed_trace_node": sorted(services - observed)}


def windows(env):
    result = {}
    for phase in ("normal", "abnormal"):
        bounds = []
        for suffix in ("START", "END"):
            value = env[f"{phase.upper()}_{suffix}"]
            if isinstance(value, bool) or not str(value).isdigit():
                raise ValueError("window bounds must be integer Unix seconds")
            bounds.append(datetime.fromtimestamp(int(value), UTC))
        if bounds[0] >= bounds[1]:
            raise ValueError("empty or reversed window")
        result[phase] = tuple(bounds)
    if result["normal"][1] > result["abnormal"][0]:
        raise ValueError("normal and abnormal windows overlap")
    return result


def validate_times(times, bounds):
    count = 0
    for value in times:
        if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("timestamps must be timezone-aware")
        if not bounds[0] <= value < bounds[1]:
            raise ValueError("telemetry timestamp outside declared half-open window")
        count += 1
    if count == 0:
        raise ValueError("required telemetry is empty")
    return count


def partition_end_boundary(rows, bounds):
    """Reconcile inclusive exporter END with half-open evidence, conservatively.

    Originals remain referenced in the audit partition. Other out-of-window or
    invalid timestamps still fail; an all-boundary input is not usable evidence.
    """
    inside, boundary = [], []
    for row in rows:
        value = row["time"]
        if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("timestamps must be timezone-aware")
        if value == bounds[1]:
            boundary.append(row)
        elif bounds[0] <= value < bounds[1]:
            inside.append(row)
        else:
            raise ValueError("telemetry timestamp outside declared window; not exact END")
    validate_times((r["time"] for r in inside), bounds)
    return {"inside": inside, "exact_end_audit": boundary,
            "original_rows": len(inside) + len(boundary)}


def _same_exported_value(left, right):
    """Type-sensitive exported-field equality, including identical NaN payloads."""
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(_same_exported_value(left[k], right[k]) for k in left)
    if isinstance(left, (list, tuple)):
        return len(left) == len(right) and all(_same_exported_value(a, b) for a, b in zip(left, right))
    if isinstance(left, float) and (math.isnan(left) or math.isnan(right)):
        return struct.pack("!d", left) == struct.pack("!d", right)
    return left == right


def exact_trace_duplicates(rows):
    """Collapse full-exported-row repeats only; reject even non-topology conflicts.

    Callers must supply all columns, not merely the graph projection. Multiplicity
    identifies repeated trace/span keys while the original archive is untouched.
    """
    unique, counts = {}, Counter()
    for row in rows:
        if any(not isinstance(row[k], str) or not row[k] for k in ("trace_id", "span_id", "service_name")):
            raise ValueError("trace/span/service identifiers must be nonempty strings")
        key = (row["trace_id"], row["span_id"])
        if key in unique and not _same_exported_value(unique[key], row):
            raise ValueError("conflicting duplicate trace/span identity")
        unique.setdefault(key, row)
        counts[key] += 1
    repeated = [{"trace_id": t, "span_id": s, "original_rows": n}
                for (t, s), n in sorted(counts.items()) if n > 1]
    return {"unique": list(unique.values()), "duplicate_groups": repeated,
            "duplicate_extra_rows": sum(n - 1 for n in counts.values()),
            "original_rows": sum(counts.values())}


def evaluator_services(injection):
    value = injection.get("ground_truth", {}).get("service")
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list) or not value:
        raise ValueError("explicit ground_truth.service required")
    if any(not isinstance(v, str) or not v.strip() or v != v.strip() for v in value):
        raise ValueError("service labels must be nonempty exact strings")
    return tuple(sorted(set(value)))


def normal_trace_graph(rows, normal_bounds):
    rows = list(rows)
    validate_times((r["time"] for r in rows), normal_bounds)
    for row in rows:
        if any(not isinstance(row[k], str) or not row[k] for k in ("trace_id", "span_id", "service_name")):
            raise ValueError("trace/span/service identifiers must be nonempty strings")
    counts = Counter((r["trace_id"], r["span_id"]) for r in rows)
    # Ambiguous identifiers are rejected, never silently resolved to a service.
    if any(n != 1 for n in counts.values()):
        raise ValueError("duplicate trace/span identity")
    spans = {(r["trace_id"], r["span_id"]): r["service_name"] for r in rows}
    edges, roots, unresolved = set(), 0, 0
    for row in rows:
        parent = row["parent_span_id"]
        if parent in (None, "", "0", "0000000000000000"):
            roots += 1
            continue
        if not isinstance(parent, str):
            raise ValueError("parent span identifier must be a string or null")
        source = spans.get((row["trace_id"], parent))
        if source is None:
            unresolved += 1
        elif source != row["service_name"]:
            edges.add((source, row["service_name"]))
    return {"nodes": sorted({r["service_name"] for r in rows}),
            "edges": sorted(edges), "span_rows": len(rows),
            "root_span_rows": roots, "unresolved_parent_rows": unresolved,
            "topology_source": "normal traces only; observed parent-to-child cross-service edges"}
