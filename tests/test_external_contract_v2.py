import copy
import pytest
from jsonschema import validate, ValidationError

from aria.investigation.external_pilot import SCHEMA, FINAL, positive_evidence_ids, schema_for_evidence, investigate_external
from aria.investigation.external_evidence import ExternalEvidence
from scripts.check_live_action_interface import fixture
from tests.test_external_pilot import answer


def evidence():
    return [{"id": "E1", "result": {"ok": True, "text": "alert"}},
            {"id": "E2", "result": {"ok": True, "entries": [{"deployment": {"sha": "a"*40}}]}},
            {"id": "E3", "result": {"ok": True, "matches": []}},
            {"id": "E4", "result": {"ok": False, "text": "error"}},
            {"id": "E5", "result": {"ok": True, "text": "   "}},
            {"id": "E6", "result": {"ok": True, "matches": [{"text": "log event"}]}}]


def test_nonempty_ids_and_no_mutation():
    before = copy.deepcopy(SCHEMA)
    assert positive_evidence_ids(evidence()) == ["E1", "E2", "E6"]
    schema_for_evidence(evidence(), contract="v2")
    assert SCHEMA == before
    assert schema_for_evidence(evidence()) == SCHEMA
    assert schema_for_evidence(evidence(), final_only=True) == FINAL


@pytest.mark.parametrize("kind,commit", [("code", "a"*40), ("no_code", None), ("unknown", None)])
def test_consistent_branches_pass(kind, commit):
    validate({"diagnosis": answer(kind, commit)}, schema_for_evidence(evidence(), True, "v2"))


@pytest.mark.parametrize("kind,commit", [("code", None), ("code", "short"), ("unknown", "a"*40), ("no_code", "a"*40)])
def test_inconsistent_branches_fail(kind, commit):
    with pytest.raises(ValidationError):
        validate({"diagnosis": answer(kind, commit)}, schema_for_evidence(evidence(), True, "v2"))


def test_empty_result_not_positive_citation():
    a = answer(); a["evidence_ids"] = ["E3"]
    with pytest.raises(ValidationError):
        validate({"diagnosis": a}, schema_for_evidence(evidence(), True, "v2"))


def test_negative_result_still_delivered(tmp_path):
    root = tmp_path / "data"; fixture(root)
    seen = []
    def complete(messages, schema):
        seen.append(messages)
        if len(seen) == 1:
            return {"request": {"operation": "search", "file": "logs.ndjson", "offset": 0, "query": "does-not-exist"}}
        assert '"matches": []' in messages[-1]["content"]
        a = answer(); a["evidence_ids"] = ["E2"]
        return {"diagnosis": a}
    r = investigate_external(ExternalEvidence(root, "case-001"), complete, contract="v2")
    assert r["status"] == "error" and len(seen) == 2


def test_v3_duplicates_retained_and_warned():
    from aria.investigation.external_pilot import check_answer
    a = answer(); a["evidence_ids"] = ["E1", "E2", "E2"]
    before = copy.deepcopy(a)
    validate({"diagnosis": a}, schema_for_evidence(evidence(), True, "v3"))
    assert check_answer(a, evidence(), "v3")["duplicate_citation_count"] == 1
    assert a == before
    with pytest.raises(ValidationError):
        validate({"diagnosis": a}, schema_for_evidence(evidence(), True, "v2"))


@pytest.mark.parametrize("bad", ["E3", "E99"])
def test_v3_still_rejects_empty_and_unknown(bad):
    a = answer(); a["evidence_ids"] = [bad]
    with pytest.raises(ValidationError):
        validate({"diagnosis": a}, schema_for_evidence(evidence(), True, "v3"))
