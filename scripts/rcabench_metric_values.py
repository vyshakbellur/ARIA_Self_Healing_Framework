"""Conservative development-only gauge value contract, without imputation.

Original rows are preserved in groups. Conflicting repeated observations are
audit-only, not averaged. This is not the upstream mean-pivot preprocessing.
"""
import json
import math
from collections import defaultdict

from scripts.rcabench_semantic_contracts import resolve_metric_service, validate_times


def prepare_service_gauges(rows, mapping, bounds, *, candidates=None):
    """Compose value and identity contracts; preserve multiplicity in the audit.

    Optional candidates are externally frozen from pre-fault observations.
    Abnormal-only services are audit-only under this development policy.
    """
    rows = list(rows)
    validate_times((r["time"] for r in rows), bounds)
    values = prepare_gauge_values(rows)
    accepted, audit = [], list(values["audit_only"])
    for group in values["accepted"]:
        identity = resolve_metric_service(group["row"], mapping)
        service = identity["service"]
        if service is None:
            audit.append({"status": "identity_" + identity["status"], "rows": group["original_rows"]})
        elif candidates is not None and service not in candidates:
            audit.append({"status": "outside_prefault_candidates", "rows": group["original_rows"]})
        else:
            accepted.append({**group, "resolved_service": service, "identity_status": identity["status"]})
    accounted = sum(len(g["original_rows"]) for g in accepted) + sum(len(g["rows"]) for g in audit)
    if accounted != len(rows):
        raise ValueError("combined preprocessing lost or duplicated original rows")
    return {"accepted": accepted, "audit_only": audit, "original_rows_accounted_for": accounted}


def prepare_gauge_values(rows):
    groups = defaultdict(list)
    audit = []
    for row in rows:
        value = row.get("value")
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            audit.append({"status": "invalid_value", "rows": [row]})
            continue
        metric = row.get("metric")
        if not isinstance(metric, str) or not metric:
            raise ValueError("nonempty metric identifier required")
        time = row["time"]
        if not hasattr(time, "isoformat") or time.tzinfo is None:
            raise ValueError("timezone-aware metric timestamp required")
        # JSON retains null/string/numeric distinctions, unlike str(value).
        attrs = json.dumps({k: v for k, v in row.items() if k not in ("time", "value")},
                           sort_keys=True, separators=(",", ":"), allow_nan=False)
        groups[(time.isoformat(), attrs)].append(row)
    accepted = []
    for key in sorted(groups):
        originals = groups[key]
        if len({r["value"] for r in originals}) != 1:
            audit.append({"status": "conflicting_repeat", "rows": originals})
        else:
            accepted.append({"row": originals[0], "original_rows": originals,
                             "identical_repeat_count": len(originals) - 1})
    return {"accepted": accepted, "audit_only": audit}
