"""Collect a snapshot diff from an explicit deployment record, never from HEAD.

This local evidence primitive does not authenticate CI records, infer causality,
redact secrets, call a model, or execute remediation. Review/redact before export.
"""

from __future__ import annotations

import hashlib
import re
import subprocess
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass(frozen=True)
class DeploymentRecord:
    service: str
    environment: str
    previous_revision: str
    deployed_revision: str
    deployed_at: datetime
    observed_at: datetime
    source_ref: str


def _aware(value: datetime) -> None:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("timestamps must be timezone-aware")


def _git(repo: Path, *args: str) -> bytes:
    return subprocess.run(
        ["git", "--no-pager", "-C", str(repo), *args],
        check=True, capture_output=True, timeout=30,
    ).stdout


def collect_deployed_changes(
    repo: Path, record: DeploymentRecord, *, as_of: datetime, max_diff_chars: int = 12000
) -> dict:
    """Return reproducible local evidence available at an investigation cutoff.

Caller supplies the deployment record and its source. The diff covers the WHOLE
repository: service ownership and relevance are not inferred from file paths.
Rollbacks are valid snapshot comparisons. Missing metadata fails closed.
"""
    if max_diff_chars < 1:
        raise ValueError("max_diff_chars must be positive")
    for value in (record.deployed_at, record.observed_at, as_of):
        _aware(value)
    if not record.deployed_at <= record.observed_at <= as_of:
        raise ValueError("deployment record must be observed after deployment and by as_of")
    if not all(v.strip() for v in (record.service, record.environment, record.source_ref)):
        raise ValueError("service, environment and source_ref are required")
    repo = repo.resolve(strict=True)
    root = Path(_git(repo, "rev-parse", "--show-toplevel").decode().strip()).resolve()
    if root != repo:
        raise ValueError("repo must be the repository root")
    revisions = (record.previous_revision, record.deployed_revision)
    for revision in revisions:
        if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", revision):
            raise ValueError("revisions must be full lowercase commit hashes")
        if _git(repo, "cat-file", "-t", revision).strip() != b"commit":
            raise ValueError("revision must identify a commit")
    options = ("--no-ext-diff", "--no-textconv", "--no-renames")
    names = _git(repo, "diff", *options, "--name-status", "-z", *revisions, "--")
    fields = names.decode("utf-8", errors="surrogateescape").split("\0")[:-1]
    changes = [{"status": fields[i], "path": fields[i + 1]}
               for i in range(0, len(fields), 2)]
    raw = _git(repo, "diff", *options, "--no-color", "--unified=3", *revisions, "--")
    decoded = raw.decode("utf-8", errors="replace")
    return {
        "schema_version": "aria.deployed-changes/v1",
        "service": record.service,
        "environment": record.environment,
        "previous_revision": record.previous_revision,
        "deployed_revision": record.deployed_revision,
        "deployed_at": record.deployed_at.isoformat(),
        "observed_at": record.observed_at.isoformat(),
        "as_of": as_of.isoformat(),
        "source_ref": record.source_ref,
        "source_authenticated": False,
        "scope": "whole_repository_snapshot_diff",
        "interpretation": "deployment_association_not_proof_of_causation",
        "changes": changes,
        "diff": decoded[:max_diff_chars],
        "diff_sha256": hashlib.sha256(raw).hexdigest(),
        "diff_bytes": len(raw),
        "diff_truncated": len(decoded) > max_diff_chars,
        "omitted_diff_chars": max(0, len(decoded) - max_diff_chars),
        "requires_redaction_before_export": True,
    }
