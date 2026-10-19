"""Exact visible deployment-to-commit join; no causal ranking or oracle fields."""
import hashlib
import json
import re

from .external_evidence import ExternalEvidence


def join_changes(alert, deploys, commits):
    if not isinstance(alert, dict) or not isinstance(alert.get("service"), str):
        raise ValueError("alert service missing")
    if not isinstance(deploys, list) or not isinstance(commits, list):
        raise ValueError("deployments and commits must be arrays")
    index = {}
    for commit in commits:
        if not isinstance(commit, dict) or not isinstance(commit.get("sha"), str) or not re.fullmatch(r"[0-9a-f]{40}", commit["sha"]):
            raise ValueError("invalid commit record")
        if commit["sha"] in index:
            raise ValueError("duplicate commit hash")
        index[commit["sha"]] = commit
    selected = []
    for deploy in deploys:
        if not isinstance(deploy, dict) or not isinstance(deploy.get("service"), str) or not isinstance(deploy.get("commit_sha"), str):
            raise ValueError("invalid deployment record")
        if deploy["service"] == alert["service"]:
            commit = index.get(deploy["commit_sha"])
            selected.append({"deployment": deploy, "commit": commit, "commit_missing": commit is None})
    return {"service": alert["service"], "entries": selected,
            "selection": "all exact alert-service deployments in source order; no causal ranking"}


class DeploymentEvidence(ExternalEvidence):
    def __init__(self, *args, candidate_order=None, **kwargs):
        if candidate_order not in (None, "source", "reversed"):
            raise ValueError("unknown candidate order")
        super().__init__(*args, **kwargs)
        self.candidate_order = candidate_order

    def deployment_context(self):
        if self.calls >= self.max_calls:
            raise RuntimeError("call budget exhausted")
        self.calls += 1
        files = ("alert.json", "context/deploys.json", "context/commits.json")
        result = {"ok": True, "case": self.case_id, "file": "context/commits.json",
                  "sha256": self._hashes["context/commits.json"],
                  "source_hashes": {f: self._hashes[f] for f in files},
                  "kind": "deployment_commit_join", "truncated": False}
        try:
            result.update(join_changes(*(json.loads(self._content[f]) for f in files)))
            if self.candidate_order is not None:
                result["selection"] = "all exact alert-service deployments; no causal ranking"
                if self.candidate_order == "reversed":
                    result["entries"] = list(reversed(result["entries"]))
            if len(json.dumps(result, ensure_ascii=True, sort_keys=True).encode()) > 8000:
                result = {"ok": False, "error": "deployment context exceeds 8000 bytes", "truncated": True}
        except (ValueError, TypeError) as error:
            result = {"ok": False, "error": str(error)}
        encoded = json.dumps(result, ensure_ascii=True, sort_keys=True)
        size = len(encoded.encode())
        if self.bytes_returned + size > self.max_bytes:
            self.audit.append({"call": self.calls, "outcome": "byte_budget_exhausted", "bytes": 0})
            raise RuntimeError("response byte budget exhausted")
        self.bytes_returned += size
        self.audit.append({"call": self.calls, "action": {"operation": "deployment_context"},
                           "ok": result["ok"], "bytes": size,
                           "response_sha256": hashlib.sha256(encoded.encode()).hexdigest()})
        return encoded
