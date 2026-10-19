import hashlib
import json

import pytest

from aria.investigation.deployment_evidence import DeploymentEvidence, join_changes
from scripts.check_live_action_interface import fixture, save, sha


def data():
    return {"service": "api"}, [{"service": "api", "commit_sha": "a"*40}, {"service": "other", "commit_sha": "c"*40},
                                {"service": "api", "commit_sha": "b"*40}], [{"sha": "a"*40, "diff": "innocent"}, {"sha": "b"*40, "diff": "change"}]


def test_all_matches_preserved_without_ranking():
    result = join_changes(*data())
    assert [r["commit"]["diff"] for r in result["entries"]] == ["innocent", "change"]


def test_missing_commit_explicit():
    a, d, c = data()
    result = join_changes(a, d, c[:1])
    assert result["entries"][1]["commit_missing"] and result["entries"][1]["commit"] is None


@pytest.mark.parametrize("which", ["duplicate", "bad_sha", "bad_array", "bad_service"])
def test_bad_join_input(which):
    a, d, c = data()
    if which == "duplicate": c.append(c[0])
    if which == "bad_sha": c[0]["sha"] = "short"
    if which == "bad_array": d = {}
    if which == "bad_service": a = {}
    with pytest.raises(ValueError): join_changes(a, d, c)


def session(root, huge=False, **kwargs):
    fixture(root)
    a, d, c = data()
    if huge: c[0]["diff"] = "x"*9000
    for name, value in zip(("alert.json", "context/deploys.json", "context/commits.json"), (a, d, c)):
        save(root / "visible/case-001" / name, value)
    manifest = json.loads((root / "input-freeze.json").read_text())
    for row in manifest["files"]: row["sha256"] = sha(root / row["path"])
    save(root / "input-freeze.json", manifest)
    save(root / "status.json", {"status": "completed", "artifact_hashes": {"input-freeze.json": sha(root / "input-freeze.json")}})
    return DeploymentEvidence(root, "case-001", **kwargs)


def test_bundle_accounting_and_hashes(tmp_path):
    s = session(tmp_path / "data")
    raw = s.deployment_context()
    result = json.loads(raw)
    assert result["ok"] and len(result["entries"]) == 2
    assert len(result["source_hashes"]) == 3
    assert s.calls == 1 and s.bytes_returned == len(raw.encode())
    assert s.audit[0]["response_sha256"] == hashlib.sha256(raw.encode()).hexdigest()


def test_bundle_overflow_not_silent_partial(tmp_path):
    result = json.loads(session(tmp_path / "data", huge=True).deployment_context())
    assert not result["ok"] and result["truncated"] and "entries" not in result


def test_session_byte_cap(tmp_path):
    s = session(tmp_path / "data", max_bytes=1)
    with pytest.raises(RuntimeError): s.deployment_context()
    assert s.calls == 1 and s.bytes_returned == 0


def test_order_changes_only_entries(tmp_path):
    root = tmp_path / "data"
    session(root)
    a = json.loads(DeploymentEvidence(root, "case-001", candidate_order="source").deployment_context())
    b = json.loads(DeploymentEvidence(root, "case-001", candidate_order="reversed").deployment_context())
    b["entries"].reverse()
    assert a == b


def test_single_entry_reversal_invariant(tmp_path):
    root = tmp_path / "data"
    session(root)
    for name in ("context/deploys.json",):
        p = root / "visible/case-001" / name
        rows = json.loads(p.read_text()); save(p, rows[:1])
    manifest = json.loads((root / "input-freeze.json").read_text())
    for row in manifest["files"]: row["sha256"] = sha(root / row["path"])
    save(root / "input-freeze.json", manifest)
    save(root / "status.json", {"status": "completed", "artifact_hashes": {"input-freeze.json": sha(root / "input-freeze.json")}})
    a = DeploymentEvidence(root, "case-001", candidate_order="source").deployment_context()
    b = DeploymentEvidence(root, "case-001", candidate_order="reversed").deployment_context()
    assert a == b
