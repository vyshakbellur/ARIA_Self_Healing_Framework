from dataclasses import replace
from datetime import datetime, timedelta, timezone
import subprocess

import pytest

from aria.investigation.deployed_changes import DeploymentRecord, collect_deployed_changes


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True,
                          capture_output=True, text=True).stdout.strip()


@pytest.fixture
def deployment(tmp_path):
    git(tmp_path, "init")
    git(tmp_path, "config", "user.name", "Test")
    git(tmp_path, "config", "user.email", "test@example.invalid")
    (tmp_path / "Dockerfile").write_text("FROM example:v1\n")
    (tmp_path / "old config.yaml").write_text("timeout: 30\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "-c", "core.hooksPath=/dev/null", "commit", "-m", "baseline")
    previous = git(tmp_path, "rev-parse", "HEAD")
    (tmp_path / "Dockerfile").write_text("FROM example:v2\n")
    (tmp_path / "old config.yaml").unlink()
    (tmp_path / "new config.yaml").write_text("timeout: 1\n")
    git(tmp_path, "add", "-A")
    git(tmp_path, "-c", "core.hooksPath=/dev/null", "commit", "-m", "deploy | config")
    deployed = git(tmp_path, "rev-parse", "HEAD")
    (tmp_path / "not-deployed.py").write_text("raise RuntimeError()\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "-c", "core.hooksPath=/dev/null", "commit", "-m", "later commit")
    now = datetime(2026, 9, 22, tzinfo=timezone.utc)
    return tmp_path, DeploymentRecord("checkout", "test", previous, deployed,
                                     now, now, "fixture://deployment/1"), now


def test_exact_deployed_diff_preserves_config_and_deletions(deployment):
    repo, record, now = deployment
    before = git(repo, "status", "--porcelain")
    result = collect_deployed_changes(repo, record, as_of=now)
    assert result == collect_deployed_changes(repo, record, as_of=now)
    assert {x["path"]: x["status"] for x in result["changes"]} == {
        "Dockerfile": "M", "new config.yaml": "A", "old config.yaml": "D"}
    assert "not-deployed" not in result["diff"]
    assert not result["source_authenticated"]
    assert result["requires_redaction_before_export"]
    assert git(repo, "status", "--porcelain") == before


def test_truncation_keeps_full_digest(deployment):
    repo, record, now = deployment
    full = collect_deployed_changes(repo, record, as_of=now)
    short = collect_deployed_changes(repo, record, as_of=now, max_diff_chars=10)
    assert short["diff_sha256"] == full["diff_sha256"]
    assert short["diff_truncated"]
    assert short["omitted_diff_chars"] == len(full["diff"]) - 10


@pytest.mark.parametrize("change", [
    {"deployed_revision": "HEAD"}, {"previous_revision": "--help"},
    {"source_ref": ""}, {"environment": " "},
    {"observed_at": datetime(2026, 9, 22)},
])
def test_invalid_metadata_rejected(deployment, change):
    repo, record, now = deployment
    with pytest.raises(ValueError):
        collect_deployed_changes(repo, replace(record, **change), as_of=now)


def test_future_record_rejected(deployment):
    repo, record, now = deployment
    with pytest.raises(ValueError, match="as_of"):
        collect_deployed_changes(repo, record, as_of=now - timedelta(seconds=1))


def test_rollback_and_no_change_are_valid(deployment):
    repo, record, now = deployment
    rollback = replace(record, previous_revision=record.deployed_revision,
                       deployed_revision=record.previous_revision)
    result = collect_deployed_changes(repo, rollback, as_of=now)
    assert {x["path"]: x["status"] for x in result["changes"]}["old config.yaml"] == "A"
    unchanged = replace(record, previous_revision=record.deployed_revision)
    assert collect_deployed_changes(repo, unchanged, as_of=now)["changes"] == []
