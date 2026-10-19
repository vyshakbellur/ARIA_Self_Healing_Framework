"""Offline visible-source index; no filesystem, evaluator, ranking or model access.

Host integration must supply verified visible commits.json and account for every
returned byte/call. This component alone is not a budgeted agent tool.
"""
import hashlib
import json
import re


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON field')
        result[key] = value
    return result


class CommitRecords:
    def __init__(self, source):
        if not isinstance(source, str) or len(source.encode('utf-8')) > 2_000_000:
            raise ValueError('Invalid source size/type')
        decoder = json.JSONDecoder(object_pairs_hook=_object)
        self._source = source
        self._hash = hashlib.sha256(source.encode('utf-8')).hexdigest()
        self._rows = []
        self._ids = {}
        pos = 0

        def whitespace(i):
            while i < len(source) and source[i] in ' \t\r\n':
                i += 1
            return i

        pos = whitespace(pos)
        if pos >= len(source) or source[pos] != '[':
            raise ValueError('Expected JSON array')
        pos = whitespace(pos + 1)
        if pos < len(source) and source[pos] != ']':
            while True:
                start = pos
                row, pos = decoder.raw_decode(source, pos)
                self._validate(row)
                sha = row['sha']
                if sha in self._ids:
                    raise ValueError('Duplicate commit ID')
                self._ids[sha] = len(self._rows)
                self._rows.append((row, start, pos))
                pos = whitespace(pos)
                if pos < len(source) and source[pos] == ',':
                    pos = whitespace(pos + 1)
                    continue
                break
        if pos >= len(source) or source[pos] != ']' or whitespace(pos + 1) != len(source):
            raise ValueError('Invalid array termination')

    @staticmethod
    def _validate(row):
        allowed = {'sha', 'timestamp', 'files_changed', 'message', 'author', 'diff'}
        if not isinstance(row, dict) or set(row) - allowed:
            raise ValueError('Unexpected record fields')
        if not isinstance(row.get('sha'), str) or not re.fullmatch(r'[0-9a-f]{40}', row['sha']):
            raise ValueError('Expected full lowercase commit SHA')
        for key in ('timestamp', 'message', 'author', 'diff'):
            if key == 'diff' and row.get(key) is None:
                continue
            if key in row and not isinstance(row[key], str):
                raise ValueError('Expected string field')
        if 'files_changed' in row and (not isinstance(row['files_changed'], list)
                or any(not isinstance(x, str) for x in row['files_changed'])):
            raise ValueError('Expected file list')

    def _envelope(self, result):
        return dict(file='context/commits.json', sha256=self._hash,
                    offset_unit='unicode_character', **result)

    @staticmethod
    def _bound(result):
        if len(json.dumps(result, ensure_ascii=True).encode()) > 8192:
            raise ValueError('Response exceeds 8192-byte limit; use original bounded reads')
        return result

    def page(self, offset=0, limit=10):
        if type(offset) is not int or not 0 <= offset <= len(self._rows):
            raise ValueError('Invalid record offset')
        if type(limit) is not int or not 1 <= limit <= 10:
            raise ValueError('Invalid page limit')
        entries = []
        for row, start, end in self._rows[offset:offset + limit]:
            entry = {k: row[k] for k in ('sha', 'timestamp', 'files_changed') if k in row}
            if 'files_changed' in entry:
                entry['files_changed'] = list(entry['files_changed'])
            entry.update(start=start, end=end, has_diff=bool(row.get('diff')))
            candidate = self._envelope(dict(records=entries + [entry], total=len(self._rows),
                next_offset=offset + len(entries) + 1))
            if len(json.dumps(candidate, ensure_ascii=True).encode()) > 8192:
                if not entries:
                    raise ValueError('Single metadata record exceeds output bound')
                break
            entries.append(entry)
        nxt = offset + len(entries)
        return self._bound(self._envelope(dict(records=entries, total=len(self._rows),
            next_offset=nxt if nxt < len(self._rows) else None)))

    def record(self, sha):
        if not isinstance(sha, str) or not re.fullmatch(r'[0-9a-f]{40}', sha):
            raise ValueError('Full exact SHA required')
        if sha not in self._ids:
            return self._bound(self._envelope(dict(found=False, sha=sha)))
        row, start, end = self._rows[self._ids[sha]]
        return self._bound(self._envelope(dict(found=True, sha=sha, start=start, end=end,
            has_diff=bool(row.get('diff')), text=self._source[start:end])))
