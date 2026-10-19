import pytest
jsonschema = pytest.importorskip("jsonschema")
Draft202012Validator = jsonschema.Draft202012Validator
ValidationError = jsonschema.ValidationError

from aria.investigation.output_contract import response_schema


def validator():
    schema = response_schema(["checkout", "pricing"])
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def diagnosis():
    return {"status": "incident", "failure_locations": ["checkout"],
            "suspected_origin": "pricing", "suspected_commit": None,
            "evidence_ids": ["E3"], **{k: "test" for k in
            ("mechanism", "counterevidence", "next_check", "mitigation", "verification", "risks")}}


def test_accepts_both_actions_and_null_origin():
    check = validator()
    check.validate({"request": {"tool": "inspect_service", "service": "pricing"}})
    check.validate({"diagnosis": diagnosis()})
    value = diagnosis()
    value.update(status="unknown", suspected_origin=None)
    check.validate({"diagnosis": value})


@pytest.mark.parametrize("key,value", [("counterevidence", []), ("risks", []),
                                      ("suspected_origin", "invented"), ("status", "fine"),
                                      ("evidence_ids", []), ("mechanism", "")])
def test_rejects_bad_field_types(key, value):
    answer = diagnosis()
    answer[key] = value
    with pytest.raises(ValidationError):
        validator().validate({"diagnosis": answer})


def test_disallows_shell_and_multiple_actions():
    for value in ({"request": {"tool": "shell", "service": "pricing"}},
                  {"request": {"tool": "inspect_signals", "service": "pricing"},
                   "diagnosis": diagnosis()}):
        with pytest.raises(ValidationError):
            validator().validate(value)


def test_schema_does_not_claim_semantic_correctness():
    answer = diagnosis()
    answer["status"] = "healthy"  # Semantic validator must reject attributed healthy faults.
    validator().validate({"diagnosis": answer})
