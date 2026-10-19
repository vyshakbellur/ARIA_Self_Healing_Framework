"""Compact observation-only projection for all comparator arms, not a causal oracle."""
import json


class TraceIdentityQuery:
    def __init__(self, observation):
        self._observation = json.loads(json.dumps(observation))

    def query(self, trace_id, offset=0, max_bytes=6000):
        if not isinstance(trace_id, str) or not trace_id:
            raise ValueError('Nonempty trace ID required')
        if type(offset) is not int or offset < 0:
            raise ValueError('Invalid offset')
        if type(max_bytes) is not int or not 1024 <= max_bytes <= 6000:
            raise ValueError('Invalid byte limit')
        observation = self._observation
        rows = []
        for index, record in enumerate(observation['spans']):
            span, resource = record['span'], record['resource']
            if span.get('traceId') != trace_id:
                continue
            host = resource.get('host.name')
            candidates = [dict(r, source_pointer=f'/runtime/{i}')
                          for i, r in enumerate(observation['runtime'])
                          if host and r.get('hostname') == host]
            rows.append({'source_pointer': f'/spans/{index}', 'resource': resource,
                         'span': {k: span[k] for k in ('traceId', 'spanId', 'parentSpanId',
                                  'name', 'startTimeUnixNano', 'endTimeUnixNano') if k in span},
                         'runtime_candidates': candidates,
                         'association': 'unknown' if not candidates else
                                        'unique_observed_match' if len(candidates) == 1 else 'ambiguous'})
        if offset > len(rows):
            raise ValueError('Offset beyond matches')
        result = {'trace_id': trace_id, 'total_matches': len(rows), 'offset': offset,
                  'records': [], 'next_offset': None,
                  'limitations': 'Projection only; full records remain at observation pointers. Host matches are unsigned observations, not temporal validity or causality proof.'}
        for position in range(offset, len(rows)):
            trial = dict(result, records=result['records'] + [rows[position]],
                         next_offset=position + 1 if position + 1 < len(rows) else None)
            if len(json.dumps(trial, ensure_ascii=True).encode()) > max_bytes:
                if not result['records']:
                    raise ValueError('Record exceeds bound; no truncation')
                result['next_offset'] = position
                break
            result = trial
        return result
