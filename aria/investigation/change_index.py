"""Paged all-service native records, without inference, oracle access or ranking."""
import hashlib
import json
import re
from .external_evidence import ExternalEvidence


class ChangeIndexEvidence(ExternalEvidence):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        commits = json.loads(self._content["context/commits.json"])
        self._deploys = json.loads(self._content["context/deploys.json"])
        if not isinstance(commits, list) or not isinstance(self._deploys, list):
            raise ValueError("native change records must be arrays")
        self._commits = {}
        for i, record in enumerate(commits):
            sha = record.get("sha") if isinstance(record, dict) else None
            if not isinstance(sha, str) or not re.fullmatch(r"[0-9a-f]{40}", sha) or sha in self._commits:
                raise ValueError("invalid or duplicate commit hash")
            self._commits[sha] = (i, json.dumps(record, ensure_ascii=True, sort_keys=True))
        for d in self._deploys:
            if not isinstance(d, dict) or any(not isinstance(d.get(k), str) for k in ("service", "timestamp", "commit_sha")):
                raise ValueError("invalid deployment record")

    def request(self, action):
        op = action.get("operation") if isinstance(action, dict) else None
        if op not in ("deployment_index", "inspect_change"):
            return super().request(action)
        if self.calls >= self.max_calls:
            raise RuntimeError("call budget exhausted")
        self.calls += 1
        audit_action = None
        try:
            serial = json.dumps(action, ensure_ascii=True, allow_nan=False)
            if len(serial) > 8192: raise ValueError("action too large")
            audit_action = json.loads(serial)
            fields = {"deployment_index": {"operation", "offset", "limit"},
                      "inspect_change": {"operation", "sha", "offset", "length"}}
            if set(action) - fields[op]: raise ValueError("unexpected fields")
            offset = action.get("offset", 0)
            if type(offset) is not int or offset < 0: raise ValueError("invalid offset")
            file = "context/deploys.json" if op == "deployment_index" else "context/commits.json"
            result = {"ok": True, "case": self.case_id, "file": file, "sha256": self._hashes[file], "kind": op}
            if op == "deployment_index":
                limit = action.get("limit", 6)
                if type(limit) is not int or not 1 <= limit <= 6 or offset > len(self._deploys):
                    raise ValueError("invalid index page")
                end = min(len(self._deploys), offset+limit)
                entries = [{"record_index": i, **{k: self._deploys[i][k] for k in ("service", "timestamp", "commit_sha")},
                            "commit_available": self._deploys[i]["commit_sha"] in self._commits} for i in range(offset, end)]
                result.update(entries=entries, total=len(self._deploys), offset=offset,
                              next_offset=end, truncated=end < len(self._deploys), offset_unit="deployment_record")
            else:
                sha = action.get("sha")
                if not isinstance(sha, str) or not re.fullmatch(r"[0-9a-f]{40}", sha):
                    raise ValueError("full lowercase hash required")
                length = action.get("length", 2048)
                if type(length) is not int or not 1 <= length <= 2048: raise ValueError("invalid length")
                found = self._commits.get(sha)
                if found is None:
                    result.update(commit_sha=sha, missing=True, text="", truncated=False)
                else:
                    index, text = found
                    if offset > len(text): raise ValueError("invalid offset")
                    end = min(len(text), offset+length)
                    result.update(commit_sha=sha, missing=False, record_index=index, text=text[offset:end],
                                  record_sha256=hashlib.sha256(text.encode()).hexdigest(),
                                  serialization="canonical JSON, complete native object", total_characters=len(text),
                                  offset=offset, next_offset=end, truncated=end < len(text), offset_unit="serialized_character")
            if len(json.dumps(result, ensure_ascii=True, sort_keys=True).encode()) > 4096:
                result = {"ok": False, "error": "response exceeds 4096 bytes; request smaller page", "truncated": True}
        except (ValueError, TypeError) as error:
            result = {"ok": False, "error": str(error)}
        encoded = json.dumps(result, ensure_ascii=True, sort_keys=True)
        size = len(encoded.encode())
        if self.bytes_returned+size > self.max_bytes:
            self.audit.append({"call": self.calls, "bytes": 0, "outcome": "byte_budget_exhausted"})
            raise RuntimeError("response byte budget exhausted")
        self.bytes_returned += size
        self.audit.append({"call": self.calls, "action": audit_action, "ok": result["ok"], "bytes": size,
                           "response_sha256": hashlib.sha256(encoded.encode()).hexdigest()})
        return encoded
