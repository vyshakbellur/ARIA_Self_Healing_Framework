"""Descriptive capture audit; not an agent score or anomaly detector."""
import json
from datetime import datetime
from pathlib import Path


def audit(root):
    result = []
    for phase in json.loads((root / 'phases.json').read_text()):
        name = phase['phase']
        start, end = [int(datetime.fromisoformat(phase[k]).timestamp() * 1e9) for k in ('start', 'end')]
        ids = {r['trace_id'] for r in phase['requests']}
        host = phase['runtime_before']['hostname']
        counts = {}
        for signal, outer, scopes, records in [
            ('logs', 'resourceLogs', 'scopeLogs', 'logRecords'),
            ('traces', 'resourceSpans', 'scopeSpans', 'spans'),
            ('metrics', 'resourceMetrics', 'scopeMetrics', 'metrics'),
        ]:
            total = inside = selected = explicit = 0
            with (root / f'{name}-{signal}.jsonl').open() as stream:
                for line in stream:
                    for group in json.loads(line).get(outer, []):
                        attrs = {a['key']: a['value'].get('stringValue') for a in group.get('resource', {}).get('attributes', [])}
                        for scope in group.get(scopes, []):
                            for record in scope.get(records, []):
                                rows = [record] if signal != 'metrics' else [
                                    point for typ in ('gauge', 'sum', 'histogram', 'exponentialHistogram', 'summary')
                                    for point in record.get(typ, {}).get('dataPoints', [])]
                                for row in rows:
                                    total += 1
                                    in_window = start <= int(row.get('timeUnixNano', row.get('startTimeUnixNano', 0))) <= end
                                    inside += in_window
                                    match = in_window and (attrs.get('host.name') == host if signal == 'metrics' else row.get('traceId') in ids)
                                    selected += match
                                    explicit += match and 'Product Catalog Fail Feature Flag Enabled' in json.dumps(row)
            counts[signal] = dict(total=total, inside_window=inside, selected=selected, explicit_fault_phrase=explicit)
        result.append(dict(phase=name, counts=counts, transition_rounds=len(phase['transitions'])))
    return {'phases': result, 'limitations': [
        'Selected logs use trace ID and timestamp, not independent span-ID admission.',
        'Metric selection is host and sample timestamp only, not anomaly detection.',
        'Cumulative metric intervals can start before the phase; no phase-local rate claim.',
        'Recovery and evaluator labels must not enter a pre-repair diagnosis packet.']}


if __name__ == '__main__':
    root = Path('experiments/runs/cycle4-iteration5-flag-journey-v1')
    result = audit(root)
    with (root / 'evidence-boundary-audit.json').open('x') as stream:
        json.dump(result, stream, indent=2)
    print(json.dumps(result, indent=2))
