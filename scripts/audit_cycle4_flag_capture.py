"""Independent admission checks for flag baseline/fault/recovery capture."""
import json
from pathlib import Path

TARGET = 'OLJCESPC7Z'
CONTROL = 'L9ECAV7KIM'


def response_pass(phase, row):
    if row.get('transport_error') or row.get('product') not in {TARGET, CONTROL}:
        return False
    if phase == 'fault' and row['product'] == TARGET:
        return row.get('status') == 500
    if row.get('status') != 200:
        return False
    try:
        body = json.loads(row['body'])
    except (ValueError, TypeError, KeyError):
        return False
    return body.get('id') == row['product'] and body.get('priceUsd') == {
        'currencyCode': 'USD', 'units': 101 if row['product'] == TARGET else 21,
        'nanos': 960000000 if row['product'] == TARGET else 950000000}


def audit(root):
    phases = json.loads((root / 'phases.json').read_text())
    status = json.loads((root / 'status.json').read_text())
    builds = json.loads((root / 'source-builds.json').read_text())
    expected = next(b['image_inspect']['Id'] for b in builds if b['revision'] == 'eb3fd1f7c0a3a65c59128a97ae644811369f6b1a')
    checks = {'phases_complete': [p['phase'] for p in phases] == ['baseline', 'fault', 'recovery'],
              'capture_complete': status.get('captured') is True,
              'mount_restored': status.get('original_flag_mount_restored') is True}
    database = []
    results = []
    for phase in phases:
        name = phase['phase']
        rows = phase['requests']
        checks[name + '_counts'] = all(sum(r.get('product') == p for r in rows) == 3 for p in (TARGET, CONTROL)) and len(rows) == 6
        before, after = phase.get('runtime_before', {}), phase.get('runtime_after', {})
        checks[name + '_runtime'] = before == after and before.get('image_id') == expected
        database += [phase.get('database_before'), phase.get('database_after')]
        spans = {}
        path = root / f'{name}-traces.jsonl'
        if path.exists():
            for line in path.open():
                for group in json.loads(line).get('resourceSpans', []):
                    attrs = {a['key']:a['value'].get('stringValue') for a in group.get('resource', {}).get('attributes', [])}
                    if attrs.get('service.name') != 'product-catalog':
                        continue
                    for scope in group.get('scopeSpans', []):
                        for span in scope.get('spans', []):
                            spans.setdefault(span['traceId'], []).append((attrs, span))
        for row in rows:
            matches = [(a,s) for a,s in spans.get(row['trace_id'], []) if s.get('name') == 'oteldemo.ProductCatalogService/GetProduct']
            identity = bool(matches) and all(a.get('host.name') == before.get('hostname') for a,s in matches)
            flag_error = any(s.get('status', {}).get('code') == 2 and
                'Product Catalog Fail Feature Flag Enabled' in json.dumps(s) for a,s in matches)
            should_error = name == 'fault' and row['product'] == TARGET
            results.append({'phase': name, 'trace_id': row['trace_id'], 'response_pass': response_pass(name, row),
                            'identity_pass': identity, 'flag_trace_pass': flag_error == should_error})
    checks['database_stable'] = bool(database) and all(isinstance(d, str) and d == database[0] for d in database)
    checks['all_request_checks'] = len(results) == 18 and all(r['response_pass'] and r['identity_pass'] and r['flag_trace_pass'] for r in results)
    return {'checks': checks, 'requests': results, 'admitted': all(checks.values()),
            'limitation': 'One explicit built-in flag scenario; no agent diagnosis or independent replication.'}


if __name__ == '__main__':
    root = Path('experiments/runs/cycle4-iteration5-flag-journey-v1')
    result = audit(root)
    with (root / 'independent-admission.json').open('x') as stream:
        json.dump(result, stream, indent=2)
    print(json.dumps(result, indent=2))
