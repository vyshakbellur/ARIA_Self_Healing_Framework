"""Pre-repair, multi-runtime evidence projection for the configuration journey."""
import json
from .journey_observation import nanos
from .mixed_observation import resource_view


def build_config_observation(root, *, max_bytes=1048576):
    phases = json.loads((root / 'phases.json').read_text())
    selected = [p for p in phases if p.get('phase') in ('baseline', 'restart_control', 'fault')]
    if [p['phase'] for p in selected] != ['baseline', 'restart_control', 'fault']:
        raise ValueError('Expected ordered pre-repair windows')
    result = dict(schema='aria.config-observation/v1', requests=[], runtime=[], spans=[], logs=[], metrics=[],
                  windows=[], configuration_observations=[], database_snapshots=[], application_log_streams=[])
    seen, previous_end = set(), None
    for phase in selected:
        start, end = nanos(phase['start']), nanos(phase['end'])
        if start >= end or (previous_end is not None and start < previous_end):
            raise ValueError('Invalid windows')
        previous_end = end
        window = {'start': phase['start'], 'end': phase['end']}
        result['windows'].append(window)
        requests = [{k:r[k] for k in ('trace_id','currency','at','status','body','transport_error') if k in r}
                    for r in phase['requests']]
        ids = {r['trace_id'] for r in requests}
        if len(ids) != len(requests) or seen & ids or any(not start <= nanos(r['at']) <= end for r in requests):
            raise ValueError('Duplicate or out-of-window request')
        seen |= ids; result['requests'].extend(requests)
        hosts = set()
        for service, record in phase['runtime_before'].items():
            runtime = {k:record[k] for k in ('container_id','hostname','image_id','started_at','service','project')}
            if runtime not in result['runtime']: result['runtime'].append(runtime)
            hosts.add(runtime['hostname'])
        front = phase['runtime_before']['frontend']
        result['configuration_observations'].append(dict(observation_window=window,
            container_id=front['container_id'], currency_addr=front['currency_addr'],
            recorded_configuration_revision=phase['config_commit']))
        result['database_snapshots'].append(dict(observation_window=window,
            at_window_start=phase['database_before'], at_window_end=phase['database_after']))
        streams = json.loads((root / f"{phase['phase']}-frontend-log-streams.json").read_text())
        result['application_log_streams'].append(dict(observation_window=window,
            container_id=front['container_id'], stdout=streams['stdout'], stderr=streams['stderr']))
        spanids = set()
        for signal, outer, scopes, records in [('spans','resourceSpans','scopeSpans','spans'),
                ('logs','resourceLogs','scopeLogs','logRecords'), ('metrics','resourceMetrics','scopeMetrics','metrics')]:
            filename = 'traces' if signal == 'spans' else signal
            with (root / f"{phase['phase']}-{filename}.jsonl").open() as stream:
                for line in stream:
                    for group in json.loads(line).get(outer, []):
                        attrs = resource_view(group)
                        for scope in group.get(scopes, []):
                            for row in scope.get(records, []):
                                if signal == 'spans':
                                    if row.get('traceId') not in ids or not start <= int(row.get('startTimeUnixNano',0)) <= int(row.get('endTimeUnixNano',0)) <= end: continue
                                    spanids.add((row['traceId'], row['spanId']))
                                    result['spans'].append({'resource':attrs, 'span':{k:row[k] for k in
                                        ('traceId','spanId','parentSpanId','name','kind','startTimeUnixNano','endTimeUnixNano','status','attributes') if k in row}})
                                elif signal == 'logs':
                                    if (row.get('traceId'),row.get('spanId')) not in spanids or not start <= int(row.get('timeUnixNano',0)) <= end: continue
                                    result['logs'].append({'resource':attrs,'record':{k:row[k] for k in
                                        ('timeUnixNano','severityText','body','attributes','traceId','spanId') if k in row}})
                                elif attrs.get('host.name') in hosts:
                                    for typ in ('gauge','sum','histogram','exponentialHistogram','summary'):
                                        data = row.get(typ,{})
                                        points = [p for p in data.get('dataPoints',[]) if start <= int(p.get('timeUnixNano',0)) <= end]
                                        if points: result['metrics'].append(dict(resource=attrs,name=row['name'],type=typ,
                                            unit=row.get('unit'),aggregationTemporality=data.get('aggregationTemporality'),
                                            isMonotonic=data.get('isMonotonic'),dataPoints=points))
    result['limitations'] = [
        'Selected laboratory requests, not production traffic or independent incidents.',
        'Timestamp-filtered snapshots; per-item exporter arrival times unavailable.',
        'Runtime and recorded configuration revision are unsigned local observations.',
        'Application image source revisions are not attested; source is reference material.',
        'Uncorrelated frontend log streams have a capture window but no per-line timestamps or request IDs.',
        'Metrics require observed host identity; services without it may be omitted.',
        'Cumulative metric intervals may start before the window; do not treat totals as window rates.',
        'No post-intervention observations included; configuration history is synthetic and original messages retained.',
    ]
    if len(json.dumps(result).encode()) > max_bytes: raise ValueError('Observation exceeds bound; no truncation')
    return result
