import hashlib
import json

import pytest

from aria.investigation.external_evidence import CORE, ExternalEvidence


def fixture_artifact(tmp_path, optional=False):
    rows = []
    for name in sorted(CORE | ({"status_feed.json"} if optional else set())):
        path = tmp_path / "visible/case-001" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("abc needle " * 20 + "Ω")
        rows.append({"path": str(path.relative_to(tmp_path)), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    (tmp_path / "input-freeze.json").write_text(json.dumps({"files": rows}))
    refresh_status(tmp_path)
    return tmp_path


def refresh_status(root):
    h = hashlib.sha256((root / "input-freeze.json").read_bytes()).hexdigest()
    (root / "status.json").write_text(json.dumps({"status": "completed", "artifact_hashes": {"input-freeze.json": h}}))


def test_catalog_optional_pagination_search(tmp_path):
    session = ExternalEvidence(fixture_artifact(tmp_path, True), "case-001")
    ask = lambda **kw: json.loads(session.request(kw))
    assert len(ask(operation="catalog")["files"]) == 9
    first = ask(operation="read", file="logs.ndjson", length=10)
    second = ask(operation="read", file="logs.ndjson", offset=first["next_offset"], length=10)
    assert first["text"] + second["text"] == ("abc needle " * 20)[:20]
    hits = ask(operation="search", file="logs.ndjson", query="needle")
    assert len(hits["matches"]) == 10 and hits["truncated"]
    rest = ask(operation="search", file="logs.ndjson", query="needle", offset=hits["next_offset"])
    assert len(rest["matches"]) == 10 and not rest["truncated"]
    assert ask(operation="search", file="logs.ndjson", query=".*")["matches"] == []
    assert session.bytes_returned == sum(r["bytes"] for r in session.audit)


@pytest.mark.parametrize("name", ["../evaluator/ground_truth.json", "/etc/passwd", "README.md", "../case-002/alert.json", "context/../alert.json", "status_feed.json"])
def test_unavailable_paths(tmp_path, name):
    s = ExternalEvidence(fixture_artifact(tmp_path), "case-001")
    assert json.loads(s.request({"operation": "read", "file": name}))["ok"] is False


def test_freeze_and_mutation(tmp_path):
    root = fixture_artifact(tmp_path)
    s = ExternalEvidence(root, "case-001")
    (root / "visible/case-001/alert.json").write_text("changed")
    assert "needle" in s.request({"operation": "read", "file": "alert.json"})
    with pytest.raises(ValueError, match="hash mismatch"):
        ExternalEvidence(root, "case-001")


def test_manifest_mutation(tmp_path):
    root = fixture_artifact(tmp_path)
    (root / "input-freeze.json").write_text('{}')
    with pytest.raises(ValueError, match="untrusted manifest"):
        ExternalEvidence(root, "case-001")


def test_symlink(tmp_path):
    root = fixture_artifact(tmp_path)
    p = root / "visible/case-001/alert.json"
    p.unlink()
    p.symlink_to(root / "visible/case-001/logs.ndjson")
    with pytest.raises(ValueError, match="symlink"):
        ExternalEvidence(root, "case-001")


def test_duplicate_missing_and_case_id(tmp_path):
    root = fixture_artifact(tmp_path)
    with pytest.raises(ValueError):
        ExternalEvidence(root, "../case-001")
    with pytest.raises(ValueError, match="missing core"):
        ExternalEvidence(root, "case-002")
    p = root / "input-freeze.json"
    manifest = json.loads(p.read_text())
    manifest["files"].append(manifest["files"][0])
    p.write_text(json.dumps(manifest))
    refresh_status(root)
    with pytest.raises(ValueError, match="duplicate"):
        ExternalEvidence(root, "case-001")


def test_budgets_and_invalid_actions(tmp_path):
    root = fixture_artifact(tmp_path)
    s = ExternalEvidence(root, "case-001", max_calls=2)
    for action in ({"operation": "shell"}, {"operation": "read", "file": "alert.json", "offset": True}):
        assert not json.loads(s.request(action))["ok"]
    with pytest.raises(RuntimeError, match="call budget"):
        s.request({"operation": "catalog"})
    s = ExternalEvidence(root, "case-001", max_bytes=1)
    with pytest.raises(RuntimeError, match="byte budget"):
        s.request({"operation": "catalog"})
    assert s.bytes_returned == 0 and s.calls == 1


@pytest.mark.parametrize("action", [None, {"operation": []}, {"operation": "catalog", "extra": 1},
                                  {"operation": "read", "file": "alert.json", "length": 4097},
                                  {"operation": "search", "file": "alert.json", "query": ""},
                                  {"operation": "search", "file": "alert.json", "query": "x" * 9000},
                                  {"operation": "catalog", "value": object()}])
def test_invalid_request_shapes(tmp_path, action):
    s = ExternalEvidence(fixture_artifact(tmp_path), "case-001")
    assert not json.loads(s.request(action))["ok"]
    assert s.calls == 1


def test_reject_unexpected_manifest_path(tmp_path):
    root = fixture_artifact(tmp_path)
    p = root / "input-freeze.json"
    data = json.loads(p.read_text())
    data["files"].append({"path": "visible/case-001/../evaluator/ground_truth.json", "sha256": "bad"})
    p.write_text(json.dumps(data))
    refresh_status(root)
    with pytest.raises(ValueError, match="unexpected"):
        ExternalEvidence(root, "case-001")
