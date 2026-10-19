"""Offline admission audit; never change captured evidence or infer model success."""
from collections import Counter
from datetime import datetime
import hashlib
import json
from scripts.cycle5_prepare_coroot import OUT, LAB


def records(path, resource_key, scope_key, item_key):
    for line in path.read_text().splitlines():
        for resource in json.loads(line).get(resource_key, []):
            attrs = resource.get('resource', {}).get('attributes', [])
            service = next((a['value'].get('stringValue') for a in attrs
                            if a['key'] == 'service.name'), 'unknown')
            for scope in resource.get(scope_key, []):
                for item in scope.get(item_key, []):
                    yield service, item


def ns(value):
    return int(datetime.fromisoformat(value).timestamp() * 1_000_000_000)


def main():
    telemetry = OUT / 'telemetry'
    spans = list(records(telemetry/'traces.jsonl', 'resourceSpans', 'scopeSpans', 'spans'))
    logs = list(records(telemetry/'logs.jsonl', 'resourceLogs', 'scopeLogs', 'logRecords'))
    metrics = list(records(telemetry/'metrics.jsonl', 'resourceMetrics', 'scopeMetrics', 'metrics'))
    phases = json.loads((OUT/'phases.json').read_text())
    results = []
    for phase in phases:
        start, end = ns(phase['start']), ns(phase['end'])
        ids = {r['trace_id'] for r in phase['requests']}
        joined = [(s, x) for s, x in spans if x.get('traceId') in ids]
        points = Counter()
        for service, metric in metrics:
            for value in metric.values():
                if isinstance(value, dict):
                    for p in value.get('dataPoints', []):
                        if start <= int(p.get('timeUnixNano', 0)) <= end:
                            points[service] += 1
        results.append(dict(phase=phase['phase'], requests=len(ids),
            trace_ids_joined=len({x['traceId'] for _, x in joined}),
            spans_by_service=dict(Counter(s for s, _ in joined)),
            phase_local_joined_spans=sum(start <= int(x['startTimeUnixNano']) <= int(x['endTimeUnixNano']) <= end for _, x in joined),
            total_joined_spans=len(joined), metric_points_by_service=dict(points),
            phase_logs=sum(start <= int(x.get('timeUnixNano', 0)) <= end for _, x in logs),
            request_joined_logs=sum(x.get('traceId') in ids for _, x in logs),
            request_ids_with_logs=len({x['traceId'] for _, x in logs if x.get('traceId') in ids}),
            request_service_coverage={trace: sorted({service for service, x in joined if x['traceId']==trace}) for trace in sorted(ids)},
            blocking_sessions=[x['pid'] for x in phase['during']['activity'] if x['blockers']]))
    recovery = phases[-1]
    checks = dict(all_requests_joined=all(p['trace_ids_joined']==p['requests'] for p in results),
                  joined_spans_phase_local=all(p['phase_local_joined_spans']==p['total_joined_spans'] for p in results),
                  metrics_each_phase=all(p['metric_points_by_service'] for p in results),
                  no_recovery_blockers=not results[-1]['blocking_sessions'],
                  no_recovery_owned_session=not any(x['application_name'].startswith('aria-c5-') for x in recovery['after']['activity']))
    report = dict(checks=checks, phases=results, total_spans=len(spans), total_logs=len(logs),
                  sha256={str(p): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in [telemetry/'traces.jsonl', telemetry/'logs.jsonl', telemetry/'metrics.jsonl',
                                    OUT/'phases.json', LAB/'Go.Dockerfile', LAB/'collector.yaml', OUT/'compose.json']},
                  interpretation='Runtime admission only. No request-correlated log coverage assumed. Not model efficacy.')
    target = OUT/'telemetry-audit.json'
    with target.open('x') as f:
        json.dump(report, f, indent=2)
        f.write('\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
