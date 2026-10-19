"""Versioned host adapter: collector records -> validated model-visible packet.

Records and exposure classification must come from a trusted collector, never from
an LLM. This adapter cannot detect answer hints in misclassified observation content.
No filesystem/network access, historical metadata synthesis, or causal verification.
"""
from dataclasses import asdict
from datetime import datetime
import json

from .evidence_envelope import EvidenceEnvelope, validate_bundle


FIELDS = frozenset({"evidence_id", "incident_id", "environment", "source_uri",
    "source_sha256", "payload_kind", "service", "revision", "cohort",
    "event_time", "available_at", "completeness", "start_byte", "end_byte", "exposure"})


def _timestamp(value):
    if type(value) is not str:
        raise ValueError("collector timestamp must be an ISO string")
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        raise ValueError("invalid collector timestamp") from None


def build_snapshot(records, sources, *, incident_id, environment, cutoff, max_bytes=65536):
    """Return immutable JSON bytes; unknown roles/fields reject the entire packet.

    ``sources`` is a trusted URI-to-immutable-bytes mapping. Oracle records need only
    an exposure field and are never serialized. Metadata of visible records is exact
    and mandatory. No output is returned until every visible record passes validation.
    """
    if type(max_bytes) is not int or max_bytes < 1:
        raise ValueError("positive byte budget required")
    if any(type(v) is not str or not v.strip() for v in (incident_id, environment)):
        raise ValueError("nonempty incident/environment required")
    items = []
    for row in records:
        if type(row) is not dict or type(row.get("exposure")) is not str:
            raise ValueError("explicit collector exposure required")
        if row["exposure"] == "evaluator_only":
            continue
        if row["exposure"] != "observation" or set(row) != FIELDS:
            raise ValueError("invalid observation contract")
        uri = row["source_uri"]
        if type(uri) is not str or uri not in sources or type(sources[uri]) is not bytes:
            raise ValueError("source absent from trusted snapshot")
        start, end = row["start_byte"], row["end_byte"]
        if type(start) is not int or type(end) is not int:
            raise ValueError("integer byte offsets required")
        metadata = {k: v for k, v in row.items() if k != "exposure"}
        for field in ("event_time", "available_at"):
            metadata[field] = _timestamp(metadata[field])
        items.append(EvidenceEnvelope(**metadata, payload=sources[uri][start:end]))
    accepted = validate_bundle(items, sources, incident_id=incident_id,
                               environment=environment, cutoff=cutoff)
    visible = []
    for item in sorted(accepted, key=lambda item: item.evidence_id):
        row = asdict(item)
        row["event_time"] = item.event_time.isoformat()
        row["available_at"] = item.available_at.isoformat()
        try:
            row["payload"] = item.payload.decode("utf-8", errors="strict")
        except UnicodeDecodeError:
            raise ValueError("v1 packet requires UTF-8 source spans") from None
        visible.append(row)
    packet = json.dumps({"schema_version": "aria.incident-snapshot.v1",
        "incident_id": incident_id, "environment": environment,
        "cutoff": cutoff.isoformat(), "evidence": visible},
        sort_keys=True, ensure_ascii=True, allow_nan=False, separators=(",", ":")).encode()
    if len(packet) > max_bytes:
        raise ValueError("snapshot exceeds byte budget; no silent truncation")
    return packet
