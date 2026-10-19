from datetime import datetime, timezone
from hashlib import sha256
import json

import pytest

from aria.investigation.incident_snapshot import build_snapshot

NOW = datetime(2026, 9, 27, tzinfo=timezone.utc)
SOURCE = b'{"data":null,"errors":[{"message":"unavailable"}]}'


def record(**changes):
    return dict(evidence_id="e1", incident_id="i1", environment="lab", source_uri="s1",
        source_sha256=sha256(SOURCE).hexdigest(), payload_kind="graphql", service="svc",
        revision="unknown", cohort="unknown", event_time=NOW.isoformat(),
        available_at=NOW.isoformat(), completeness="partial", start_byte=0,
        end_byte=len(SOURCE), exposure="observation") | changes


def build(rows=None, sources=None, **kwargs):
    return build_snapshot([record()] if rows is None else rows,
        {"s1": SOURCE} if sources is None else sources, incident_id="i1",
        environment="lab", cutoff=NOW, **kwargs)


def test_integrated_native_payload_and_scope():
    packet = json.loads(build())
    assert packet["schema_version"] == "aria.incident-snapshot.v1"
    assert packet["evidence"][0]["payload"] == SOURCE.decode()
    assert packet["evidence"][0]["completeness"] == "partial"


def test_oracle_mutation_cannot_change_packet():
    for label in ("upstream", "downstream", "unknown"):
        oracle = dict(exposure="evaluator_only", source_uri="oracle", label=label)
        assert build([oracle, record()], {"s1": SOURCE, "oracle": label.encode()}) == build()
    assert build([{"exposure": "evaluator_only"}, record()]) == build()


@pytest.mark.parametrize("field", list(record()))
def test_missing_metadata_rejected(field):
    row = record()
    del row[field]
    with pytest.raises(ValueError):
        build([row])


@pytest.mark.parametrize("change", [
    {"exposure": "unknown"}, {"exposure": []}, {"extra": "answer"},
    {"available_at": "2026-09-28T00:00:00+00:00"},
    {"available_at": "2026-09-27T00:00:00"}, {"event_time": None},
    {"source_sha256": "0" * 64}, {"incident_id": "other"},
    {"environment": "prod"}, {"start_byte": True}, {"source_uri": "oracle"},
])
def test_invalid_metadata_rejected(change):
    with pytest.raises(ValueError):
        build([record(**change)])


def test_duplicate_and_exact_budget():
    with pytest.raises(ValueError):
        build([record(), record()])
    packet = build()
    assert build(max_bytes=len(packet)) == packet
    with pytest.raises(ValueError):
        build(max_bytes=len(packet)-1)


def test_order_and_mutation():
    rows = [record(evidence_id="e2"), record()]
    packet = build(rows)
    assert packet == build(list(reversed(rows)))
    rows[0]["service"] = "changed"
    assert json.loads(packet)["evidence"][1]["service"] == "svc"


def test_non_utf8_rejected():
    source = b'\xff'
    with pytest.raises(ValueError, match="UTF-8"):
        build([record(source_sha256=sha256(source).hexdigest(), end_byte=1)], {"s1": source})


def test_empty_scope_still_has_explicit_packet():
    assert json.loads(build([]))["evidence"] == []
