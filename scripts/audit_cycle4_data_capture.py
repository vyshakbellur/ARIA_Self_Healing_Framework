"""Independent business/identity admission, not LLM accuracy."""
import json
from pathlib import Path


def expected_response(phase, row):
    target = row.get('product') == 'OLJCESPC7Z'
    if row.get('product') not in ('OLJCESPC7Z', 'L9ECAV7KIM') or row.get('status') != 200 or row.get('transport_error'):
        return False
    try:
        body = json.loads(row['body'])
    except (KeyError, TypeError, ValueError):
        return False
    return isinstance(body, dict) and body.get('id') == row['product'] and body.get('priceUsd') == {
        'currencyCode': 'USD', 'units': (10100 if phase == 'fault' else 101) if target else 21,
        'nanos': 960000000 if target else 950000000}


def audit(root):
    phases = json.loads((root / 'phases.json').read_text())
    status = json.loads((root / 'status.json').read_text())
    original = json.loads((root / 'original-database.json').read_text())
    builds = json.loads((root / 'source-builds.json').read_text())
    image = next(b['image_inspect']['Id'] for b in builds if b['revision'] == 'eb3fd1f7c0a3a65c59128a97ae644811369f6b1a')
    checks = {'phases_complete': [p['phase'] for p in phases] == ['baseline', 'fault', 'recovery'],
              'capture_complete': status.get('captured') is True and status.get('failure') is None,
              'cleanup': status.get('database_restored') is True and status.get('cleanup_error') is None,
              'flags_unchanged': status.get('flags_unchanged') is True}
    checks['expected_original_prices'] = original.splitlines().count('OLJCESPC7Z|USD|101|960000000') == 1 and original.splitlines().count('L9ECAV7KIM|USD|21|950000000') == 1
    checks['sql_negative_control'] = json.loads((root / 'sql-negative-control.json').read_text()) == {'zero_rows_rejected': True, 'database_unchanged': True}
    results = []
    runtimes = []
    for phase in phases:
        name = phase['phase']
        expected_db = '\n'.join('OLJCESPC7Z|USD|10100|960000000' if line == 'OLJCESPC7Z|USD|101|960000000' else line
                                for line in original.split('\n')) if name == 'fault' else original
        checks[name + '_database'] = phase.get('database_before') == expected_db == phase.get('database_after')
        runtime = phase.get('runtime_before', {})
        runtimes.extend([runtime, phase.get('runtime_after')])
        checks[name + '_image'] = runtime.get('image_id') == image
        requests = phase['requests']
        checks[name + '_counts'] = len(requests) == 6 and all(sum(r.get('product') == p for r in requests) == 3 for p in ('OLJCESPC7Z', 'L9ECAV7KIM'))
        spans = {}
        with (root / f'{name}-traces.jsonl').open() as stream:
            for line in stream:
                for group in json.loads(line).get('resourceSpans', []):
                    attrs = {a['key']: a['value'].get('stringValue') for a in group.get('resource', {}).get('attributes', [])}
                    if attrs.get('service.name') != 'product-catalog':
                        continue
                    for scope in group.get('scopeSpans', []):
                        for span in scope.get('spans', []):
                            if span.get('name') == 'oteldemo.ProductCatalogService/GetProduct':
                                spans.setdefault(span['traceId'], []).append((attrs, span))
        for row in requests:
            matches = spans.get(row['trace_id'], [])
            results.append(dict(phase=name, trace_id=row['trace_id'], response_pass=expected_response(name, row),
                identity_pass=bool(matches) and all(a.get('host.name') == runtime.get('hostname') for a, s in matches),
                trace_success=bool(matches) and all(s.get('status', {}).get('code', 0) != 2 for a, s in matches)))
    checks['runtime_stable_across_phases'] = bool(runtimes) and all(r == runtimes[0] for r in runtimes)
    checks['unique_requests'] = len({r['trace_id'] for r in results}) == 18
    checks['all_requests'] = len(results) == 18 and all(r['response_pass'] and r['identity_pass'] and r['trace_success'] for r in results)
    return dict(checks=checks, requests=results, admitted=all(checks.values()),
                limitation='One authored data scenario; no agent diagnosis, executed agent repair or independent replication.')


if __name__ == '__main__':
    root = Path('experiments/runs/cycle4-iteration8-data-journey-v1')
    result = audit(root)
    with (root / 'independent-admission.json').open('x') as stream:
        json.dump(result, stream, indent=2)
    with (root / 'admission-source.py').open('x') as stream:
        stream.write(Path(__file__).read_text())
    print(json.dumps(result, indent=2))
