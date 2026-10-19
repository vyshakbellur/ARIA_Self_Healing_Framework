import copy
import json

import pytest

from aria.investigation.acquisition import functional_packet
from aria.investigation.bounded_workflow import investigate
from aria.investigation.output_contract import response_schema
from scripts.analyze_acquisition_comparison import reconstruct, delivered_evidence
from scripts.run_acquisition_comparison import LIMITS, OPTIONS


def example():
    packet = functional_packet({"service_inventory": ["api"], "evidence": [
        {"id": "E3", "data": [{"service": "api", "region": "eu", "client": "web",
                                "requests": 1, "errors": 0}]}]})
    diagnosis = {"status": "healthy", "failure_locations": [], "suspected_origin": None,
                 "suspected_commit": None, "evidence_ids": ["E3"],
                 **{k: "test" for k in ("mechanism", "counterevidence", "next_check",
                                       "mitigation", "verification", "risks")}}
    spec = {"model": "test-model", "options": OPTIONS, "limits": LIMITS}
    calls = []
    def client(messages):
        calls.append({"request": {"model": spec["model"], "messages": copy.deepcopy(messages),
            "format": response_schema(packet["service_inventory"]), "options": OPTIONS,
            "stream": False, "keep_alive": "1m"}, "raw": {"model": spec["model"],
            "done": True, "done_reason": "stop", "eval_count": 10,
            "message": {"content": json.dumps({"diagnosis": diagnosis})}}})
        return {"diagnosis": diagnosis}
    result = investigate(packet, client, max_checks=4, evidence_first=True, acquisition="deterministic")
    return packet, spec, calls, result


def test_reconstruction_without_network():
    packet, spec, calls, expected = example()
    result, budget = reconstruct({"acquisition": "deterministic"}, packet, calls, spec)
    assert result == expected and budget.calls == 1 and budget.output_tokens == 10
    assert delivered_evidence(calls) == {"evidence_ids": ["E3"], "source_services": []}


@pytest.mark.parametrize("field", ["messages", "options", "raw", "missing", "extra"])
def test_request_and_response_binding(field):
    packet, spec, calls, _ = example()
    calls = copy.deepcopy(calls)
    if field == "messages":
        calls[0]["request"]["messages"][0]["content"] = "mutated"
    elif field == "options":
        calls[0]["request"]["options"]["temperature"] = 1
    elif field == "raw":
        calls[0].pop("raw")
    elif field == "missing":
        calls.clear()
    else:
        calls.append(copy.deepcopy(calls[0]))
    with pytest.raises(AssertionError):
        reconstruct({"acquisition": "deterministic"}, packet, calls, spec)


def test_wrong_model_is_rejected_not_scored_as_healthy():
    packet, spec, calls, _ = example()
    calls[0]["raw"]["model"] = "different-model"
    result, _ = reconstruct({"acquisition": "deterministic"}, packet, calls, spec)
    assert result["status"] == "error" and result["diagnosis"] is None


def test_delivered_sources_are_service_specific_not_entire_repository():
    calls = [{"request": {"messages": [{"role": "user", "content": json.dumps({
        "read_only_tool_result": {"evidence_ids": ["E7"], "source": [
            {"service": "api", "content": "source text"}]}})}]}}]
    assert delivered_evidence(calls) == {"evidence_ids": ["E7"], "source_services": ["api"]}
