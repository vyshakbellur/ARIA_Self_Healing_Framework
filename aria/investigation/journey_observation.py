"""Explicit pre-repair view of a laboratory journey; evaluator data stays outside."""
import json
from datetime import datetime
from .mixed_observation import request_view, resource_view


def nanos(value):
    date = datetime.fromisoformat(value)
    if date.tzinfo is None:
        raise ValueError('Timezone required')
    return int(date.timestamp() * 1e9)


def build_journey_observation(root, *, max_bytes=262144):
    phases = json.loads((root / 'phases.json').read_text())
    selected = [p for p in phases if p.get('phase') in ('baseline', 'fault')]
    if [p['phase'] for p in selected] != ['baseline', 'fault']:
        raise ValueError('Expected ordered pre-repair windows')
    result = dict(schema='aria.journey-observation/v1', requests=[], runtime=[], spans=[], logs=[], metrics=[], windows=[], database_snapshots=[])
    seen = set()
    previous_end = None
    for phase in selected:
        start, end = nanos(phase['start']), nanos(phase['end'])
        if start >= end or (previous_end is not None and start < previous_end):
            raise ValueError('Invalid or overlapping windows')
        previous_end = end
        result['windows'].append({'start': phase['start'], 'end': phase['end']})
        requests = request_view(phase['requests'])
        ids = {r['trace_id'] for r in requests}
        if len(ids) != len(requests) or seen & ids or any(not start <= nanos(r['at']) <= end for r in requests):
            raise ValueError('Duplicate or out-of-window request')
        seen |= ids
        result['requests'].extend(requests)
        runtime = {k: phase['runtime_before'][k] for k in ('container_id', 'hostname', 'image_id', 'started_at')}
        if runtime not in result['runtime']:
            result['runtime'].append(runtime)
        result['database_snapshots'].append({'observation_window': result['windows'][-1],
            'at_window_start': phase['database_before'], 'at_window_end': phase['database_after']})
        spanids = set()
        for signal, outer, scopes, records in [('spans', 'resourceSpans', 'scopeSpans', 'spans'),
                ('logs', 'resourceLogs', 'scopeLogs', 'logRecords'), ('metrics', 'resourceMetrics', 'scopeMetrics', 'metrics')]:
            filename = 'traces' if signal == 'spans' else signal
            with (root / f"{phase['phase']}-{filename}.jsonl").open() as stream:
                for line in stream:
                    for group in json.loads(line).get(outer, []):
                        attrs = resource_view(group)
                        for scope in group.get(scopes, []):
                            for row in scope.get(records, []):
                                if signal == 'spans':
                                    if row.get('traceId') not in ids or not start <= int(row.get('startTimeUnixNano', 0)) <= int(row.get('endTimeUnixNano', 0)) <= end:
                                        continue
                                    spanids.add((row['traceId'], row['spanId']))
                                    result['spans'].append({'resource': attrs, 'span': {k: row[k] for k in
                                        ('traceId','spanId','parentSpanId','name','kind','startTimeUnixNano','endTimeUnixNano','status','attributes') if k in row}})
                                elif signal == 'logs':
                                    if (row.get('traceId'), row.get('spanId')) not in spanids or not start <= int(row.get('timeUnixNano', 0)) <= end:
                                        continue
                                    result['logs'].append({'resource': attrs, 'record': {k: row[k] for k in
                                        ('timeUnixNano','severityText','body','attributes','traceId','spanId') if k in row}})
                                elif attrs.get('host.name') == runtime['hostname']:
                                    for typ in ('gauge','sum','histogram','exponentialHistogram','summary'):
                                        data = row.get(typ, {})
                                        points = [p for p in data.get('dataPoints', []) if start <= int(p.get('timeUnixNano', 0)) <= end]
                                        if points:
                                            result['metrics'].append({'resource': attrs, 'name': row['name'], 'type': typ,
                                                'unit': row.get('unit'), 'aggregationTemporality': data.get('aggregationTemporality'),
                                                'isMonotonic': data.get('isMonotonic'), 'dataPoints': points})
    result['limitations'] = [
        'Selected laboratory requests, not population traffic or independent incidents.',
        'Timestamp-filtered saved observations; exporter arrival times were not recorded per item.',
        'Runtime identity is an unsigned local observation, not continuous deployment attestation.',
        'Database values were sampled within the named windows; exact SQL observation instants are unavailable.',
        'Cumulative metric intervals can predate these windows; no phase-local rate or anomaly claim.',
        'Only pre-repair snapshots are included; no recovery outcomes or intervention commands.',
    ]
    if len(json.dumps(result).encode()) > max_bytes:
        raise ValueError('Observation exceeds bound; no silent truncation')
    return result
