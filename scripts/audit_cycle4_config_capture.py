"""Independent business and request-identity admission; no model scoring."""
import json
import subprocess
from decimal import Decimal
from datetime import datetime
from pathlib import Path


def expected_response(phase, row):
    if row.get('transport_error') or row.get('currency') not in ('USD', 'EUR'):
        return False
    if phase == 'fault' and row['currency'] == 'EUR':
        return type(row.get('status')) is int and 400 <= row['status'] <= 599
    if row.get('status') != 200: return False
    try:
        body = json.loads(row['body']); price = body['priceUsd']
        actual = Decimal(price['units']) + Decimal(price['nanos']) / 10**9
        expected = Decimal('101.96') / (Decimal('1.1305') if row['currency'] == 'EUR' else 1)
        return (body['id'] == 'OLJCESPC7Z' and price['currencyCode'] == row['currency']
                and abs(actual - expected) < Decimal('0.00000001'))
    except (KeyError, TypeError, ValueError, ArithmeticError): return False


def audit(root):
    phases = json.loads((root / 'phases.json').read_text())
    status = json.loads((root / 'status.json').read_text())
    original = json.loads((root / 'original-database.json').read_text())
    checks = dict(phases_complete=[p['phase'] for p in phases] == ['baseline', 'restart_control', 'fault', 'recovery'],
                  capture_complete=status.get('captured') is True and status.get('failure') is None,
                  cleanup=status.get('configuration_restored') is True and status.get('cleanup_error') is None,
                  flags_unchanged=status.get('flags_unchanged') is True)
    results, frontend_ids = [], []
    baseline_runtime = phases[0]['runtime_before']
    for phase in phases:
        name = phase['phase']; before = phase['runtime_before']; after = phase['runtime_after']
        start = int(datetime.fromisoformat(phase['start']).timestamp() * 1e9)
        end = int(datetime.fromisoformat(phase['end']).timestamp() * 1e9)
        frontend_ids.append(before['frontend']['container_id'])
        checks[name+'_runtime_stable'] = before == after
        checks[name+'_images_unchanged'] = all(before[s]['image_id'] == baseline_runtime[s]['image_id'] for s in before)
        checks[name+'_dependencies_stable'] = all(before[s] == baseline_runtime[s] for s in ('currency', 'product-catalog', 'postgresql'))
        checks[name+'_endpoint'] = before['frontend']['currency_addr'] == ('product-catalog:3550' if name == 'fault' else 'currency:7001')
        recorded = json.loads(subprocess.run(['git', '-C', str(root / 'config-history'), 'show',
                              phase['config_commit'] + ':frontend.json'], check=True,
                              capture_output=True, text=True).stdout)
        checks[name+'_config_commit_matches_runtime'] = recorded == {'services': {'frontend': {
            'environment': {'CURRENCY_ADDR': before['frontend']['currency_addr']}}}}
        checks[name+'_data_unchanged'] = original == phase['database_before'] == phase['database_after']
        checks[name+'_counts'] = len(phase['requests']) == 6 and all(sum(r['currency'] == c for r in phase['requests']) == 3 for c in ('USD', 'EUR'))
        traces = {}
        with (root / f'{name}-traces.jsonl').open() as stream:
            for line in stream:
                for group in json.loads(line).get('resourceSpans', []):
                    attrs = {a['key']: a['value'].get('stringValue') for a in group.get('resource', {}).get('attributes', [])}
                    for scope in group.get('scopeSpans', []):
                        for span in scope.get('spans', []):
                            if start <= int(span['startTimeUnixNano']) <= int(span['endTimeUnixNano']) <= end:
                                traces.setdefault(span['traceId'], []).append((attrs, span))
        for row in phase['requests']:
            spans = traces.get(row['trace_id'], [])
            front = [(a,s) for a,s in spans if a.get('service.name') == 'frontend']
            catalog = [(a,s) for a,s in spans if a.get('service.name') == 'product-catalog' and s['name'] == 'oteldemo.ProductCatalogService/GetProduct']
            conversion = [(a,s) for a,s in spans if a.get('service.name') == 'currency' and s['name'] == 'Currency/Convert']
            error_expected = name == 'fault' and row['currency'] == 'EUR'
            results.append(dict(phase=name, currency=row['currency'], trace_id=row['trace_id'],
                response_pass=expected_response(name,row),
                frontend_binding=bool(front) and all(a.get('container.id') == before['frontend']['container_id'] for a,s in front),
                catalog_binding=bool(catalog) and all(a.get('host.name') == before['product-catalog']['hostname'] and s.get('status',{}).get('code',0) != 2 for a,s in catalog),
                frontend_error_matches=any(s.get('status',{}).get('code') == 2 for a,s in front) == error_expected,
                healthy_conversion_observed=bool(conversion) if row['currency'] == 'EUR' and not error_expected else None,
                currency_span_count=len(conversion)))
    checks['frontend_recreated_each_phase'] = len(set(frontend_ids)) == 4
    checks['ordered_windows'] = all(datetime.fromisoformat(a['end']) <= datetime.fromisoformat(b['start'])
                                   for a,b in zip(phases, phases[1:]))
    checks['unique_requests'] = len({r['trace_id'] for r in results}) == 24
    checks['business_and_trace_checks'] = len(results) == 24 and all(
        all(r[k] for k in ('response_pass','frontend_binding','catalog_binding','frontend_error_matches'))
        and r['healthy_conversion_observed'] is not False for r in results)
    return dict(checks=checks, requests=results, admitted=all(checks.values()),
                limitations=['One authored scenario; repeats are not independent incidents.',
                             'No model diagnosis or autonomous repair evaluated.',
                             'Currency spans lack instance identity; absence alone is not causal proof.',
                             'Public application source-image revision remains unattested.'])


if __name__ == '__main__':
    root = Path('experiments/runs/cycle4-iteration16-config-journey-v1')
    result = audit(root)
    with (root / 'independent-admission.json').open('x') as stream: json.dump(result, stream, indent=2)
    with (root / 'admission-source.py').open('x') as stream: stream.write(Path(__file__).read_text())
    print(json.dumps(result, indent=2))
