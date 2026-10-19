"""Read an explicitly supplied, versioned service map and architecture document.

No graph inference, Markdown relationship extraction, or service discovery occurs.
Mesh/registry exporters can provide this normalized contract; no live connector is
implemented here. Source text remains untrusted and local until export review.
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime
from pathlib import Path, PurePosixPath

from .deployed_changes import _aware, _git


def _file(repo: Path, revision: str, path: str) -> str:
    if not isinstance(path, str) or not path or "\x00" in path:
        raise ValueError("invalid repository path")
    parsed = PurePosixPath(path)
    if parsed.is_absolute() or ".." in parsed.parts or str(parsed) != path:
        raise ValueError("repository paths must be normalized and relative")
    # Read committed content, not the working tree; never execute retrieved source.
    return _git(repo, "show", f"{revision}:{path}").decode("utf-8")


def load_architecture_context(
    repo: Path, revision: str, *, environment: str, captured_at: datetime,
    as_of: datetime, manifest_path: str = "services.json", max_chars: int = 24000,
) -> dict:
    for value in (captured_at, as_of):
        _aware(value)
    if captured_at > as_of:
        raise ValueError("architecture snapshot unavailable at as_of")
    if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", revision):
        raise ValueError("full commit revision required")
    if max_chars < 1:
        raise ValueError("max_chars must be positive")
    raw = _file(repo, revision, manifest_path)
    manifest = json.loads(raw)
    if manifest["environment"] != environment:
        raise ValueError("architecture environment mismatch")
    services = manifest["services"]
    if not isinstance(services, dict) or not services:
        raise ValueError("nonempty explicit service map required")
    evidence = []
    for service, spec in sorted(services.items()):
        if not service.strip() or not isinstance(spec["calls"], list):
            raise ValueError("invalid service declaration")
        if any(target not in services for target in spec["calls"]):
            raise ValueError("undeclared dependency target")
        if not isinstance(spec["source_paths"], list) or not spec["source_paths"]:
            raise ValueError("explicit source paths required")
        for path in spec["source_paths"]:
            content = _file(repo, revision, path)
            evidence.append({"service": service, "path": path, "content": content,
                             "sha256": hashlib.sha256(content.encode()).hexdigest()})
    document_path = manifest["architecture_document"]
    document = _file(repo, revision, document_path)
    # Fail explicitly rather than silently truncate potentially relevant code.
    if len(raw) + len(document) + sum(len(x["content"]) for x in evidence) > max_chars:
        raise ValueError("architecture/source budget exceeded; retrieval narrowing required")
    return {"schema_version": "aria.supplied-architecture/v1",
            "environment": environment, "revision": revision,
            "captured_at": captured_at.isoformat(), "as_of": as_of.isoformat(),
            "manifest_path": manifest_path,
            "manifest_sha256": hashlib.sha256(raw.encode()).hexdigest(),
            "services": services, "source": evidence,
            "document": {"path": document_path, "content": document,
                         "sha256": hashlib.sha256(document.encode()).hexdigest()},
            "interpretation": "declared_architecture_not_observed_request_path",
            "source_authenticated": False, "requires_redaction_before_export": True}
