import json
import pytest

from aria.investigation.external_evidence import ExternalEvidence
from scripts.check_live_action_interface import control, fixture, request_body, reuse_fixture


def test_fixture_reuse_preserves_bytes(tmp_path):
    source, target = tmp_path / "old", tmp_path / "new"
    markers = fixture(source)
    assert reuse_fixture(source, target) == markers
    for file in source.rglob("*"):
        if file.is_file():
            assert file.read_bytes() == (target / file.relative_to(source)).read_bytes()


def test_fixture_reuse_rejects_mutation(tmp_path):
    source = tmp_path / "old"
    fixture(source)
    (source / "visible/case-001/context/commits.json").write_text('{}')
    with pytest.raises(ValueError, match="hash mismatch"):
        reuse_fixture(source, tmp_path / "new")


def test_request_snapshot_does_not_alias_conversation():
    messages = [{"role": "user", "content": "initial"}]
    body = request_body("gemma3:4b", messages)
    messages[0]["content"] = "changed"
    messages.append({"role": "user", "content": "hidden fact"})
    assert body["messages"] == [{"role": "user", "content": "initial"}]


def test_request_then_grounded_answer(tmp_path):
    root = tmp_path / "artifact"
    marker = fixture(root)["case-001"]
    seen = []
    def complete(messages):
        seen.append(messages[:])
        if len(seen) == 1:
            assert marker not in json.dumps(messages)
            return {"request": {"tool": "inspect_deployment", "service": "api"}}
        assert marker in messages[-1]["content"]
        return {"diagnosis": {"status": "unknown", "failure_locations": [], "suspected_origin": None,
                "suspected_commit": None, "evidence_ids": ["E6"], "mechanism": marker,
                **{k: "Interface control only" for k in ("counterevidence", "next_check", "mitigation", "verification", "risks")}}}
    result = control(complete, ExternalEvidence(root, "case-001"), marker, True)
    assert result["passed"] and result["retrieved"] and len(seen) == 2


def test_invalid_first_stops_without_retrieval(tmp_path):
    root = tmp_path / "artifact"
    marker = fixture(root)["case-001"]
    s = ExternalEvidence(root, "case-001")
    result = control(lambda _: {"request": {"tool": "inspect_service", "service": "api"}}, s, marker, False)
    assert result["first_valid"] and not result["requested"] and not result["passed"]
    assert s.calls == 0


def test_transport_failure_preserved(tmp_path):
    root = tmp_path / "artifact"
    marker = fixture(root)["case-001"]
    def fail(_):
        raise TimeoutError("control timeout")
    result = control(fail, ExternalEvidence(root, "case-001"), marker, False)
    assert result["status"] == "error" and "TimeoutError" in result["error"]
