import pytest

from aria.investigation.external_pilot import check_answer, investigate_external, native_answer
from aria.investigation.external_evidence import ExternalEvidence
from scripts.check_live_action_interface import fixture


def answer(kind="unknown", commit=None):
    return {"cause_kind": kind, "root_cause_commit": commit, "first_failing_service": "api",
            "blast_radius": [], "remediation": "verify before action", "explanation": "insufficient evidence",
            "next_verification": "check deployment", "evidence_ids": ["E1"]}


def test_none_and_unknown_are_distinct():
    assert native_answer(answer("no_code"))["root_cause_commit"] == "none"
    assert native_answer(answer())["root_cause_commit"] is None


@pytest.mark.parametrize("kind,commit", [("code", None), ("code", "abcdefg"), ("no_code", "a"*40), ("unknown", "a"*40)])
def test_inconsistent_decisions_rejected(kind, commit):
    with pytest.raises(ValueError):
        check_answer(answer(kind, commit), [{"id": "E1"}])


def test_reference_validity_is_not_entailment():
    result = check_answer(answer("code", "a"*40), [{"id": "E2", "text": "a"*40}])
    assert not result["citations_valid"] and result["commit_occurs_in_delivered_evidence"]
    assert result["causal_entailment"] == "not_automatically_evaluated"


def test_loop_retrieval_and_snapshot(tmp_path):
    root = tmp_path / "data"
    fixture(root)
    captured = []
    def complete(messages, schema):
        captured.append(messages)
        if len(captured) == 1:
            return {"request": {"operation": "read", "file": "context/commits.json", "offset": 0, "length": 512}}
        return {"diagnosis": answer()}
    result = investigate_external(ExternalEvidence(root, "case-001"), complete)
    assert result["status"] == "completed" and len(result["delivered"]) == 2
    assert len(captured[0]) == 2 and len(captured[1]) == 4


def test_context_budget_prevents_call(tmp_path):
    root = tmp_path / "data"
    fixture(root)
    def unexpected(*args):
        pytest.fail("must not call")
    result = investigate_external(ExternalEvidence(root, "case-001"), unexpected, max_message_bytes=1)
    assert result["status"] == "context_budget_exhausted" and result["diagnosis"] is None
