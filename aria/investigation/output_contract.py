"""Typed decoding contract; semantic evidence validation remains separate."""

import copy
import json


def response_schema(services):
    text = {"type": "string", "minLength": 1}
    service = {"type": "string", "enum": list(services)}
    nullable_service = {"type": ["string", "null"], "enum": [*services, None]}
    fields = {
        "status": {"type": "string", "enum": ["healthy", "incident", "unknown"]},
        "failure_locations": {"type": "array", "items": service, "uniqueItems": True},
        "suspected_origin": nullable_service,
        "suspected_commit": {"type": ["string", "null"]},
        "evidence_ids": {"type": "array", "items": text, "minItems": 1, "uniqueItems": True},
        **{key: text for key in ("mechanism", "counterevidence", "next_check", "mitigation",
                                "verification", "risks")},
    }
    diagnosis = {"type": "object", "properties": fields,
                 "required": list(fields), "additionalProperties": False}
    request_fields = {"tool": {"type": "string", "enum": ["inspect_signals", "inspect_service",
                                                          "inspect_deployment"]},
                      "service": service}
    request = {"type": "object", "properties": request_fields,
               "required": list(request_fields), "additionalProperties": False}
    return {"oneOf": [
        {"type": "object", "properties": {"request": request}, "required": ["request"],
         "additionalProperties": False},
        {"type": "object", "properties": {"diagnosis": diagnosis}, "required": ["diagnosis"],
         "additionalProperties": False},
    ]}


def schema_for_messages(services, messages, version="v1"):
    """V2 constrains references using delivered user evidence, never packet truth.

    Status remains the model's choice. A candidate commit is not declared causal.
    V1 stays byte-for-byte structurally compatible with frozen experiments.
    """
    base = response_schema(services)
    if version == "v1":
        return base
    if version != "v2":
        raise ValueError("unknown output contract version")
    commits, observed = set(), set()
    for message in messages:
        if message["role"] != "user":
            continue
        value = json.loads(message["content"])
        for evidence in value.get("evidence", []):
            observed.add(evidence["id"])
            if evidence["id"] == "E6":
                change = evidence["data"]
                if change.get("deployment_event", False) and change.get("deployed_revision"):
                    commits.add(change["deployed_revision"])
        result = value.get("read_only_tool_result", {})
        observed.update(result.get("evidence_ids", []))
        change = result.get("deployment") or {}
        if ("E6" in result.get("evidence_ids", []) and change.get("deployment_event", False)
                and change.get("deployed_revision")):
            commits.add(change["deployed_revision"])
    branches = [base["oneOf"][0]]
    for status in ("healthy", "incident", "unknown"):
        branch = copy.deepcopy(base["oneOf"][1])
        fields = branch["properties"]["diagnosis"]["properties"]
        fields["status"]["enum"] = [status]
        fields["suspected_commit"]["enum"] = [*sorted(commits), None] if status == "incident" else [None]
        # V1 reuses its text-schema object across fields. Replace this leaf rather
        # than mutating it, which would constrain every explanation to an ID.
        fields["evidence_ids"]["items"] = {"type": "string", "enum": sorted(observed)}
        if status == "healthy":
            fields["failure_locations"]["maxItems"] = 0
            fields["suspected_origin"]["enum"] = [None]
        branches.append(branch)
    return {"oneOf": branches}


def validate_decoded_contract(value, schema, version="v1"):
    if version == "v1":
        return
    from jsonschema import Draft202012Validator
    errors = list(Draft202012Validator(schema).iter_errors(value))
    if errors:
        raise ValueError("provider response violates v2 output contract")
