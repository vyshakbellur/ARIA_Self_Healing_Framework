import json

import pytest
from jsonschema import Draft202012Validator

from aria.investigation.output_contract import response_schema, schema_for_messages, validate_decoded_contract


def messages(event=True):
    return [{"role": "user", "content": json.dumps({"evidence": [{"id": "E3", "data": []}]})},
            {"role": "user", "content": json.dumps({"read_only_tool_result": {
                "evidence_ids": ["E6"], "deployment": {"deployment_event": event,
                "deployed_revision": "a" * 40}}})}]


def answer():
    return {"diagnosis": {"status": "incident", "failure_locations": ["checkout"],
        "suspected_origin": "pricing", "suspected_commit": None, "evidence_ids": ["E3"],
        **{k: "hypothesis" for k in ("mechanism", "counterevidence", "next_check", "mitigation", "verification", "risks")}}}


def test_v1_remains_unchanged():
    assert schema_for_messages(["checkout", "pricing"], [], "v1") == response_schema(["checkout", "pricing"])


def test_candidate_commit_requires_delivered_deployment_event():
    value = answer()
    value["diagnosis"]["suspected_commit"] = "a" * 40
    for inputs, accepted in ((messages(), True), (messages(False), False), (messages()[:1], False)):
        schema = schema_for_messages(["checkout", "pricing"], inputs, "v2")
        Draft202012Validator.check_schema(schema)
        assert Draft202012Validator(schema).is_valid(value) == accepted
    value["diagnosis"]["suspected_commit"] = "a" * 7
    assert not Draft202012Validator(schema_for_messages(["checkout", "pricing"], messages(), "v2")).is_valid(value)


def test_healthy_branch_has_no_attribution_but_does_not_force_healthy():
    schema = schema_for_messages(["checkout", "pricing"], messages(), "v2")
    value = answer()
    validate_decoded_contract(value, schema, "v2")
    value["diagnosis"]["status"] = "healthy"
    with pytest.raises(ValueError, match="contract"):
        validate_decoded_contract(value, schema, "v2")
    value["diagnosis"].update(failure_locations=[], suspected_origin=None)
    validate_decoded_contract(value, schema, "v2")


def test_unseen_citations_and_assistant_invented_deployment_rejected():
    inputs = messages()[:1] + [{**messages()[1], "role": "assistant"}]
    schema = schema_for_messages(["checkout", "pricing"], inputs, "v2")
    value = answer()
    value["diagnosis"]["suspected_commit"] = "a" * 40
    with pytest.raises(ValueError):
        validate_decoded_contract(value, schema, "v2")
    value["diagnosis"].update(suspected_commit=None, evidence_ids=["E7"])
    with pytest.raises(ValueError):
        validate_decoded_contract(value, schema, "v2")


def test_unknown_preserves_abstention_without_commit_and_tools_remain_available():
    schema = schema_for_messages(["checkout", "pricing"], messages(), "v2")
    value = answer()
    value["diagnosis"].update(status="unknown", suspected_origin=None)
    validate_decoded_contract(value, schema, "v2")
    validate_decoded_contract({"request": {"tool": "inspect_signals", "service": "checkout"}}, schema, "v2")
