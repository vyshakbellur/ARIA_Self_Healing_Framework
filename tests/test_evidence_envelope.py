from dataclasses import FrozenInstanceError, replace
from datetime import datetime, timedelta, timezone
from hashlib import sha256

import pytest

from aria.investigation.evidence_envelope import EvidenceEnvelope, validate_bundle, validate_envelope


NOW = datetime(2026, 9, 27, tzinfo=timezone.utc)
SOURCE = 'prefix é {"errors":[]} suffix'.encode()


def envelope(**changes):
    item = EvidenceEnvelope("e1", "incident-1", "lab", "snapshot:one",
        sha256(SOURCE).hexdigest(), "graphql", "frontend", "unknown", "unknown",
        NOW, NOW, "partial", 7, 9, SOURCE[7:9])
    return replace(item, **changes)


def check(item, source=SOURCE, **changes):
    scope = dict(incident_id="incident-1", environment="lab", cutoff=NOW)
    return validate_envelope(item, source, **(scope | changes))


@pytest.mark.parametrize("kind", ["rest", "soap", "graphql", "grpc", "queue", "browser"])
def test_protocol_neutral_and_exact_unicode_bytes(kind):
    item = check(envelope(payload_kind=kind))
    assert item.payload.decode() == "é"
    assert item.completeness == "partial"


@pytest.mark.parametrize("changes", [
    {"source_sha256": "0" * 64}, {"incident_id": "another"},
    {"environment": "production"}, {"start_byte": -1}, {"end_byte": 999},
    {"start_byte": True}, {"end_byte": 7}, {"payload": b"invented"},
    {"payload": bytearray(SOURCE[7:9])}, {"event_time": NOW.replace(tzinfo=None)},
    {"available_at": NOW + timedelta(seconds=1)},
    {"event_time": NOW + timedelta(seconds=1)},
    {"available_at": NOW - timedelta(seconds=1)}, {"completeness": ""},
    {"completeness": []}, {"evidence_id": " "}, {"revision": None},
])
def test_rejects_invalid_contract(changes):
    with pytest.raises(ValueError):
        check(envelope(**changes))


def test_cutoff_and_source_mutation():
    with pytest.raises(ValueError):
        check(envelope(), cutoff=NOW.replace(tzinfo=None))
    with pytest.raises(ValueError):
        check(envelope(), SOURCE + b"changed")
    with pytest.raises(ValueError):
        check(envelope(), bytearray(SOURCE))


def test_equal_instants_different_timezones():
    assert check(envelope(available_at=NOW.astimezone(timezone(timedelta(hours=2)))))


def test_bundle_duplicate_missing_and_scope():
    sources = {"snapshot:one": SOURCE}
    for items, snapshot in [([envelope(), envelope()], sources),
                            ([envelope()], {}),
                            ([envelope(), envelope(evidence_id="e2", incident_id="other")], sources)]:
        with pytest.raises(ValueError):
            validate_bundle(items, snapshot, incident_id="incident-1", environment="lab", cutoff=NOW)


def test_immutable_accepted_bundle():
    items = [envelope()]
    sources = {"snapshot:one": SOURCE}
    accepted = validate_bundle(items, sources, incident_id="incident-1", environment="lab", cutoff=NOW)
    items.clear()
    sources.clear()
    assert accepted == (envelope(),)
    with pytest.raises(FrozenInstanceError):
        accepted[0].payload = b"changed"
