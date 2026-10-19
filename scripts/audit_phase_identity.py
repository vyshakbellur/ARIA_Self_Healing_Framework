"""Read-only audit of resource identity restricted to recorded request traces."""
import json
from pathlib import Path


def audit(root):
    result = []
    for phase in json.loads((root / 'phases.json').read_text()):
        ids = {r['trace_id'] for r in phase['requests']}
        resources = {i: set() for i in ids}
        fields = ['service.name', 'service.version', 'service.instance.id', 'container.id', 'host.name']
        for line in (root / (phase['phase'] + '-traces.jsonl')).read_text().splitlines():
            for group in json.loads(line).get('resourceSpans', []):
                attrs = {a['key']: a['value'].get('stringValue') for a in group.get('resource', {}).get('attributes', [])}
                if attrs.get('service.name') != 'product-catalog':
                    continue
                identity = tuple(attrs.get(k) for k in fields)
                for scope in group.get('scopeSpans', []):
                    for span in scope.get('spans', []):
                        if span['traceId'] in ids:
                            resources[span['traceId']].add(identity)
        observed = set().union(*resources.values())
        result.append({'phase': phase['phase'], 'requests': len(ids),
                       'covered': sum(bool(v) for v in resources.values()),
                       'multiple_resources': sum(len(v) > 1 for v in resources.values()),
                       'resources': [dict(zip(fields, v)) for v in sorted(observed, key=str)],
                       'runtime_identity_recorded': 'runtime_identity' in phase})
    return result


if __name__ == '__main__':
    root = Path('experiments/runs/cycle2-iteration16-price-barrier-v1')
    result = audit(root)
    out = Path('experiments/runs/cycle3-iteration9-identity-audit-v1')
    out.mkdir(exist_ok=False)
    (out / 'audit.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
