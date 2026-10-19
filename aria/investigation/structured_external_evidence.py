"""Opt-in commit operations over the same verified visible evidence and budget.

Cycle4's adapter stays unchanged. Only the request method may be exposed to an
agent; the host object and its private data are not tools.
"""
import json
from aria.investigation.external_evidence import ExternalEvidence, sha256
from aria.investigation.commit_records import CommitRecords


class StructuredExternalEvidence(ExternalEvidence):
    def request(self, action):
        op = action.get('operation') if isinstance(action, dict) else None
        if not isinstance(op, str) or op not in ('commit_page', 'commit_record'):
            return super().request(action)
        if self.calls >= self.max_calls:
            raise RuntimeError('call budget exhausted')
        self.calls += 1
        audit_action = None
        try:
            try:
                serialized = json.dumps(action, ensure_ascii=True, allow_nan=False)
            except (TypeError, ValueError):
                raise ValueError('action must be JSON') from None
            if len(serialized) > 8192:
                raise ValueError('action too large')
            audit_action = json.loads(serialized)
            fields = ({'operation', 'offset', 'limit'} if op == 'commit_page'
                      else {'operation', 'sha'})
            if set(action) - fields:
                raise ValueError('Invalid fields')
            # Construct only from the parent's manifest-verified immutable snapshot.
            # Never read paths, oracle data, or caller-supplied source strings.
            index = CommitRecords(self._content['context/commits.json'])
            result = (index.page(action.get('offset', 0), action.get('limit', 10))
                      if op == 'commit_page' else index.record(action.get('sha')))
            response = dict(ok=True, case=self.case_id, **result)
            if len(json.dumps(response, ensure_ascii=True, sort_keys=True).encode()) > 8500:
                raise ValueError('Structured response exceeds bound')
        except (ValueError, RecursionError):
            response = dict(ok=False, error='Invalid structured request or unsupported commit source; use bounded read/search')
        encoded = json.dumps(response, ensure_ascii=True, sort_keys=True)
        size = len(encoded.encode('utf-8'))
        if self.bytes_returned + size > self.max_bytes:
            self.audit.append(dict(call=self.calls, outcome='byte_budget_exhausted', bytes=0))
            raise RuntimeError('response byte budget exhausted')
        self.bytes_returned += size
        self.audit.append(dict(call=self.calls, action=audit_action, ok=response['ok'],
                               bytes=size, response_sha256=sha256(encoded.encode())))
        return encoded
