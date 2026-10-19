import copy
import json

import pytest

from aria.investigation.bounded_workflow import investigate
from scripts.analyze_bounded_incident_replay import replay


def trajectory():
    packet = {"service_inventory": ["shop"], "evidence": []}
    calls = []
    def client(messages):
        value = {"request": {"tool": "inspect_signals", "service": "shop"}}
        calls.append({"messages": copy.deepcopy(messages),
                      "raw": {"done": True, "done_reason": "stop",
                              "message": {"content": json.dumps(value)}}})
        return value
    result = investigate(packet, client, max_checks=1)
    return packet, calls, result


def test_reconstructs_budget_exhaustion_without_model():
    packet, calls, result = trajectory()
    assert replay(packet, calls, 1) == result


@pytest.mark.parametrize("mutation,match", [
    ("messages", "messages differ"), ("missing", "missing recorded"),
    ("extra", "unused recorded"), ("transport", "transport failure")])
def test_rejects_corrupt_trajectory(mutation, match):
    packet, calls, _ = trajectory()
    if mutation == "messages":
        calls[0]["messages"][0]["content"] = "tampered"
    elif mutation == "missing":
        calls.pop()
    elif mutation == "extra":
        calls.append(copy.deepcopy(calls[-1]))
    else:
        calls[0].pop("raw")
    with pytest.raises(AssertionError, match=match):
        replay(packet, calls, 1)


def test_interface_gate_is_model_specific_and_requires_all_roots():
    from scripts.run_bounded_incident_replay import validate_controls
    rows = [{"kind": "interface", "schema_visible": True, "status": "valid",
             "root_correct": True, "expected_root": root} for root in ("checkout", "pricing", None)]
    validate_controls(rows, {"model": "gemma3:12b"}, "gemma3:12b")
    with pytest.raises(ValueError, match="same model"):
        validate_controls(rows, {"model": "gemma3:4b"}, "gemma3:12b")
    with pytest.raises(ValueError, match="must pass"):
        validate_controls(rows[:-1], {"model": "gemma3:12b"}, "gemma3:12b")
    rows[-1]["root_correct"] = False
    with pytest.raises(ValueError, match="must pass"):
        validate_controls(rows, {"model": "gemma3:12b"}, "gemma3:12b")
