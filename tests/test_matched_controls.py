import copy
import json

import pytest

from scripts.prepare_matched_controls import observable, project
from scripts.run_incident_replay import prepare_case


def test_matched_pair_preserves_raw_and_causal_evidence(tmp_path):
    packets = []
    for i, service in enumerate(("pricing", "checkout")):
        case = f"case-{i}"
        jobs = prepare_case(tmp_path, case, f"matched_{service}_regression", service, False, service)
        raw = jobs[1]["packet"]
        saved = copy.deepcopy(raw)
        packet = project(raw)
        assert raw == saved
        assert [e for e in packet["evidence"] if e["id"] in ("E6", "E7")] == [
            e for e in raw["evidence"] if e["id"] in ("E6", "E7")]
        logs = next(e["data"] for e in packet["evidence"] if e["id"] == "E4")
        spans = next(e["data"] for e in packet["evidence"] if e["id"] == "E5")
        assert {(l["trace_id"], l["span_id"]) for l in logs} == {(s["trace_id"], s["span_id"]) for s in spans}
        for span in spans:
            if span["service"] == "pricing":
                assert any(s["span_id"] == span["parent_span_id"] and s["trace_id"] == span["trace_id"]
                           and s["service"] == "checkout" for s in spans)
        recovered = json.loads((tmp_path / case / "predesigned-rollback-observations.json").read_text())
        assert all(r["body"] == {"total": 1250, "currency": "USD"} for r in recovered["requests"])
        assert jobs[1]["truth"]["causal_commit"]
        packets.append(packet)
    assert observable(packets[0]) == observable(packets[1])
    altered = copy.deepcopy(packets[1])
    next(e for e in altered["evidence"] if e["id"] == "E3")["data"][0]["errors"] = 0
    assert observable(packets[0]) != observable(altered)


def minimal_packet():
    return {"limitations": [], "evidence": [
        {"id": "E1", "data": {"revision": "a", "captured_at": "now", "services": {"api": {}}}},
        {"id": "E3", "data": [{"requests": 3, "errors": 3, "mean_duration_ms": 1}]},
        {"id": "E4", "data": [{"trace_id": "t", "span_id": "s", "time": "now",
                                "message": "KeyError: amount", "region": "eu"}]},
        {"id": "E5", "data": [{"trace_id": "t", "span_id": "s", "parent_span_id": None,
                                "duration_ms": 1, "status": 500}]}]}


def test_projection_normalizes_only_declared_noise():
    original = minimal_packet()
    noise = copy.deepcopy(original)
    noise["evidence"][0]["data"].update(revision="b", captured_at="later")
    noise["evidence"][1]["data"][0]["mean_duration_ms"] = 99
    for e in noise["evidence"][2:]:
        e["data"][0].update(trace_id="other-trace", span_id="other-span")
    noise["evidence"][2]["data"][0]["time"] = "later"
    noise["evidence"][3]["data"][0]["duration_ms"] = 99
    assert project(original) == project(noise)


@pytest.mark.parametrize("index,field,value", [
    (1, "requests", 4), (1, "errors", 0), (2, "message", "Different failure"),
    (2, "region", "us"), (3, "status", 200), (3, "parent_span_id", "missing-parent")])
def test_projection_does_not_hide_functional_or_relationship_changes(index, field, value):
    packet = minimal_packet()
    altered = copy.deepcopy(packet)
    altered["evidence"][index]["data"][0][field] = value
    assert project(packet) != project(altered)
