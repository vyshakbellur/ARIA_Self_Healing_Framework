"""Host-side evidence integrity checks, not authorization or causal verification.

Adapters supply independently established identity/times and allowlisted source bytes.
Never let the model choose these metadata or fetch arbitrary source URIs. Source
content remains untrusted. Redaction and oracle exclusion precede this boundary.
"""
from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256


def _aware(value):
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("timezone-aware datetime required")
    return value


@dataclass(frozen=True)
class EvidenceEnvelope:
    evidence_id: str
    incident_id: str
    environment: str
    source_uri: str
    source_sha256: str
    payload_kind: str
    service: str
    revision: str  # explicit 'unknown' is permitted; not proof of deployment
    cohort: str
    event_time: datetime
    available_at: datetime
    completeness: str  # describes collector coverage, not the selected byte span
    start_byte: int
    end_byte: int
    payload: bytes


def validate_envelope(item, source, *, incident_id, environment, cutoff):
    """Return the immutable envelope after verifying one exact half-open byte span.

    Cutoff is investigation snapshot time, not incident onset. Both event time and
    availability must precede it; clock skew is rejected for adapter reconciliation.
    A partial/unknown source can be inspected but is never upgraded to complete.
    """
    if type(item) is not EvidenceEnvelope or type(source) is not bytes:
        raise ValueError("immutable envelope and source bytes required")
    for value in (incident_id, environment, item.evidence_id, item.incident_id,
                  item.environment, item.source_uri, item.source_sha256,
                  item.payload_kind, item.service, item.revision, item.cohort):
        if type(value) is not str or not value.strip():
            raise ValueError("nonempty string identity required")
    if item.incident_id != incident_id or item.environment != environment:
        raise ValueError("evidence scope mismatch")
    cutoff = _aware(cutoff)
    if _aware(item.event_time) > cutoff or _aware(item.available_at) > cutoff:
        raise ValueError("evidence after cutoff")
    if item.available_at < item.event_time:
        raise ValueError("availability precedes event; reconcile clocks")
    if type(item.completeness) is not str or item.completeness not in {"complete", "partial", "unknown"}:
        raise ValueError("explicit completeness required")
    if sha256(source).hexdigest() != item.source_sha256:
        raise ValueError("source hash mismatch")
    if (type(item.start_byte) is not int or type(item.end_byte) is not int
            or not 0 <= item.start_byte < item.end_byte <= len(source)):
        raise ValueError("invalid nonempty byte span")
    if type(item.payload) is not bytes or item.payload != source[item.start_byte:item.end_byte]:
        raise ValueError("payload does not match source span")
    return item


def validate_bundle(items, sources, *, incident_id, environment, cutoff):
    """All-or-nothing validation against a trusted URI-to-bytes snapshot.

    No filesystem or network access. Duplicate IDs are rejected even when identical.
    Returns an immutable tuple so caller list mutations cannot alter the accepted set.
    """
    _aware(cutoff)
    accepted, seen = [], set()
    for item in items:
        if type(item) is not EvidenceEnvelope:
            raise ValueError("invalid envelope")
        if type(item.evidence_id) is not str or type(item.source_uri) is not str:
            raise ValueError("invalid evidence identity")
        if item.evidence_id in seen:
            raise ValueError("duplicate evidence ID")
        if item.source_uri not in sources:
            raise ValueError("source not in trusted snapshot")
        accepted.append(validate_envelope(item, sources[item.source_uri],
                        incident_id=incident_id, environment=environment, cutoff=cutoff))
        seen.add(item.evidence_id)
    return tuple(accepted)
