"""Explicit event-time projection of a public, developer-exposed Coroot replay."""
import copy
from datetime import datetime
import hashlib
import json
from pathlib import PurePosixPath
import re

from .pilot_library import PilotLibrary
from .reviewed_bundle import validate_window


def ns(value):
    value = datetime.fromisoformat(value)
    if value.tzinfo is None:
        raise ValueError('Timezone required')
    return int(value.timestamp() * 1_000_000_000)


def project(capture, start, end):
    low, high = ns(start), ns(end)
    if low >= high:
        raise ValueError('Invalid window')
    phases = json.loads((capture/'phases.json').read_text())
    requests = [copy.deepcopy(r) for p in phases for r in p['requests']
                if low <= ns(r['at']) <= high
                and ns(r['at']) + int(r['elapsed_seconds']*1e9) <= high]
    ids = {r['trace_id'] for r in requests}
    snapshots = []
    for phase in phases:
        for key in ('before', 'during', 'after'):
            item = phase[key]
            if low <= ns(item['at']) <= high:
                # Drop application_name uniformly: it is evaluator-assigned here.
                snapshots.append(dict(at=item['at'], locks=copy.deepcopy(item['locks']),
                    activity=[{k: copy.deepcopy(row[k]) for k in
                        ('pid','backend_start','state','wait_event_type','wait_event','query','blockers')}
                        for row in item['activity']]))
    result = dict(window=dict(start=start,end=end), requests=requests,
                  spans=[], logs=[], metrics=[], database_snapshots=snapshots)
    for filename, resources, scopes, items, target in [
            ('traces','resourceSpans','scopeSpans','spans','spans'),
            ('logs','resourceLogs','scopeLogs','logRecords','logs'),
            ('metrics','resourceMetrics','scopeMetrics','metrics','metrics')]:
        for line in (capture/'telemetry'/f'{filename}.jsonl').read_text().splitlines():
            for resource in json.loads(line).get(resources, []):
                attrs = resource['resource'].get('attributes', [])
                service = next((a['value'].get('stringValue') for a in attrs if a['key']=='service.name'), 'unknown')
                for scope in resource.get(scopes, []):
                    for raw in scope.get(items, []):
                        item = copy.deepcopy(raw)
                        if target=='spans':
                            keep = item.get('traceId') in ids and low <= int(item['startTimeUnixNano']) <= int(item['endTimeUnixNano']) <= high
                        elif target=='logs':
                            keep = low <= int(item.get('timeUnixNano',0)) <= high
                        else:
                            keep = False
                            for value in item.values():
                                if isinstance(value,dict) and 'dataPoints' in value:
                                    value['dataPoints'] = [p for p in value['dataPoints'] if low <= int(p.get('timeUnixNano',0)) <= high]
                                    keep |= bool(value['dataPoints'])
                        if keep:
                            result[target].append(dict(service=service, **{ {'spans':'span','logs':'log','metrics':'metric'}[target]:item}))
    result['limitations'] = [
        'Developer-exposed authored incident adaptation, not an independent holdout.',
        'Event-time filtered replay; item arrival times were not recorded, so online availability is not proven.',
        'Metric points retain cumulative intervals; point counts are not error frequency.',
        'Database application_name omitted uniformly because names are evaluator-assigned; observed query text and blocker identities retained.',
        'Application source is a reviewed subset at one revision, not full repository/history access.',
        'No application change history supplied; revision identifies source, not necessarily a causal change.',
        'Only selected request traces are exposed; no claim of complete traffic coverage.']
    validate_window(result)
    return result


def build(capture, source, start, end):
    observation = project(capture,start,end)
    docs = {'observation/'+k:json.dumps(v,indent=2) for k,v in observation.items()}
    # JSONL keeps complete records readable within the existing bounded tool.
    for key in ('requests','spans','logs','database_snapshots'):
        docs['observation/'+key] = '\n'.join(json.dumps(row,separators=(',',':')) for row in observation[key])
    metric_lines = []
    for row in observation['metrics']:
        metric = row['metric']
        for kind, value in metric.items():
            if not isinstance(value,dict) or 'dataPoints' not in value:
                continue
            for point in value['dataPoints']:
                single = copy.deepcopy(row)
                single['metric'][kind]['dataPoints'] = [point]
                metric_lines.append(json.dumps(single,separators=(',',':')))
    docs['observation/metrics'] = '\n'.join(metric_lines)
    manifest = json.loads((source/'manifest.json').read_text())
    revision = manifest['pin']
    if not re.fullmatch('[0-9a-f]{40}',revision):
        raise ValueError('Invalid source revision')
    scope = []
    for row in manifest['files']:
        name = row['path']
        if not name.startswith('services/'):
            continue
        path = PurePosixPath(name)
        if '..' in path.parts or path.is_absolute():
            raise ValueError('Invalid source path')
        target = source/name
        if not target.resolve().is_relative_to(source.resolve()):
            raise ValueError('Source escape')
        raw = target.read_bytes()
        if len(raw)!=row['bytes'] or hashlib.sha256(raw).hexdigest()!=row['sha256']:
            raise ValueError('Source mismatch')
        docs[f'source/{revision}/{name}'] = raw.decode()
        scope.append(dict(path=name,revision=revision,sha256=row['sha256']))
    docs['source_scope'] = json.dumps(scope,indent=2)
    runtime = json.loads((capture/'runtime-before.json').read_text())
    docs['runtime'] = json.dumps([{k:r[k] for k in ('service','container_id','image_id','started_at')}
        for r in runtime if ns(r['started_at'])<=ns(end)],indent=2)
    docs['instrumentation/gateway_outer.py'] = (capture/'gateway_outer.py').read_text()
    docs['source_runtime_limits'] = (
        'Runtime image IDs are observed. Source files are locally recorded build inputs at the listed pin, not signed attestations. '
        'Gateway uses the supplied external instrumentation adapter; application code unchanged. '
        'Go builds use an ARM adaptation of the upstream Dockerfile. Original Dockerfiles are reference, not exact ARM build recipes. '
        'Revision association is not proof of causality. No recent application commits are available in this evidence set.')
    return PilotLibrary(docs), observation
