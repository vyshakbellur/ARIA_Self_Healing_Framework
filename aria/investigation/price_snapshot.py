"""Trusted offline lab projection. Not a generic protocol adapter or full RCA input."""
from datetime import datetime, timezone
from hashlib import sha256
import json

from .incident_snapshot import build_snapshot


def verify_source(builds, image, source):
    matches = [b for b in builds if b["exit_code"] == 0 and b["image_inspect"]["Id"] == image]
    if len(matches) != 1 or sha256(source).hexdigest() != matches[0]["source_sha256"]:
        raise ValueError("ambiguous or mismatched image/source build")
    return {"image": image, "source_sha256": sha256(source).hexdigest(),
            "assurance": "local recorded build; not signed attestation"}


def observation_packet(phases, traces, *, cutoff, max_bytes=65536):
    selected = [p for p in phases if p["phase"] == "fault"]
    if len(selected) != 1:
        raise ValueError("exactly one incident phase required")
    phase = selected[0]
    if phase["trace_barrier"]["complete"] is not True:
        raise ValueError("incomplete trace capture")
    available = datetime.fromisoformat(phase["trace_available_at"])
    rows, sources = [], {}
    def add(kind, value, event, service="unknown", revision="unknown"):
        raw = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
        identity = f"e{len(rows):03d}"
        uri = f"snapshot://incident-001/{identity}"
        sources[uri] = raw
        rows.append(dict(evidence_id=identity, incident_id="incident-001", environment="local-lab",
            source_uri=uri, source_sha256=sha256(raw).hexdigest(), payload_kind=kind,
            service=service, revision=revision, cohort="unknown", event_time=event.isoformat(),
            available_at=available.isoformat(), completeness="partial", start_byte=0,
            end_byte=len(raw), exposure="observation"))
    ids = set()
    for request in phase["requests"]:
        ids.add(request["trace_id"])
        # Deliberately exclude authored target/control cohort labels.
        add("http.response", {k: request[k] for k in ("trace_id", "product", "status", "body", "error") if k in request},
            datetime.fromisoformat(request["at"]), "frontend")
    add("database.rows", {"rows": phase["database"], "columns": ["id", "price_currency_code", "price_units", "price_nanos"]}, available, "postgresql")
    add("deployment.image", {"image": phase["running_image"]}, available, "product-catalog", phase["running_image"])
    coverage = {i: set() for i in ids}
    for line in traces.splitlines():
        for resource in json.loads(line).get("resourceSpans", []):
            service = next((a["value"].get("stringValue") for a in resource.get("resource", {}).get("attributes", []) if a["key"] == "service.name"), "unknown")
            for scope in resource.get("scopeSpans", []):
                for span in scope.get("spans", []):
                    if span["traceId"] not in ids:
                        continue
                    coverage[span["traceId"]].add(service)
                    event = datetime.fromtimestamp(int(span["endTimeUnixNano"])/1e9, timezone.utc)
                    add("otel.span", {k: span[k] for k in ("traceId", "spanId", "parentSpanId", "name", "kind", "startTimeUnixNano", "endTimeUnixNano", "status") if k in span}, event, service)
    if not ids or any(not {"frontend", "product-catalog"} <= services for services in coverage.values()):
        raise ValueError("missing incident request trace coverage")
    return build_snapshot(rows, sources, incident_id="incident-001", environment="local-lab",
                          cutoff=cutoff, max_bytes=max_bytes)
