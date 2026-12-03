import json
from pathlib import Path
from unittest.mock import patch
import pytest
from scripts.aiopslab_feasibility import hotel_ids, probe
from scripts.aiopslab_feasibility import recovery_verdict
from scripts.aiopslab_agent import command


def test_rejects_empty_success_response():
    with pytest.raises(ValueError, match="No hotel"):
        hotel_ids('{"type":"FeatureCollection","features":[]}')


def test_stable_identity_order():
    body = {"type": "FeatureCollection", "features": [{"id": "2"}, {"id": "1"}]}
    assert hotel_ids(json.dumps(body)) == ["1", "2"]


@pytest.mark.parametrize("body", ["not json", '{"type":"error"}', '{"type":"FeatureCollection","features":[{"id":""}]}'])
def test_rejects_invalid_payloads(body):
    with pytest.raises(ValueError):
        hotel_ids(body)


def test_probe_records_transport_failure_without_success():
    with patch("urllib.request.urlopen", side_effect=TimeoutError("timed out")):
        samples = probe("http://127.0.0.1:18080")
    assert len(samples) == 3
    assert all(not row["ok"] and "timed out" in row["error"] for row in samples)


def test_requires_fault_and_matching_recovery():
    healthy = [{"ok": True, "hotels": ["1", "2"]}] * 3
    fault = [{"ok": False}]
    assert recovery_verdict(healthy, fault, healthy, True)["verified_recovery"]
    assert not recovery_verdict(healthy, healthy, healthy, True)["verified_recovery"]
    assert not recovery_verdict(healthy, fault, healthy, False)["verified_recovery"]
    assert not recovery_verdict(healthy, fault, [{"ok": True, "hotels": ["1"]}] * 3, True)["verified_recovery"]
    assert not recovery_verdict([], fault, healthy, True)["verified_recovery"]


@pytest.mark.parametrize("action", [
    {"action": "inspect", "resource": "secrets", "name": ""},
    {"action": "logs", "resource": "", "name": "--namespace=default"},
    {"action": "undo", "resource": "", "name": "geo;rm -rf /"},
    {"action": "delete", "resource": "pods", "name": "geo"},
])
def test_rejects_scope_escape_and_unavailable_tools(action):
    with pytest.raises(ValueError):
        command(action)


def test_rollout_is_argument_vector():
    assert command({"action": "undo", "resource": "", "name": "geo"}) == ["rollout", "undo", "deployment/geo"]


def test_published_summary_recomputes_from_captures():
    from scripts.summarize_aiopslab_feasibility import summarize
    folder = Path(__file__).resolve().parents[1] / "experiments/artifacts/aiopslab-feasibility-20261203"
    actual = summarize(folder)
    assert actual == json.loads((folder / "summary.json").read_text())
    assert actual["faulted_native_false_positive"] is True
    assert actual["verdict"]["verified_recovery"] is True
    assert actual["agent_turns"] == 8
