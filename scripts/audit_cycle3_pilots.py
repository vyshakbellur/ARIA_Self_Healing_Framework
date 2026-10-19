"""Artifact-only accounting and citation-access checks, not semantic grading."""
import json
from pathlib import Path
import re


def audit(root):
    result = json.loads((root / 'result.json').read_text())
    rows = [json.loads(x) for x in (root / 'trajectory.jsonl').read_text().splitlines()]
    retrieved = {}
    queries = []
    for row in rows:
        if 'tool_call' not in row:
            continue
        output = row['tool_result']
        document = output.get('document')
        retrieved.setdefault(document, set()).update(v['line'] for v in output.get('lines', []))
        queries.append({'arguments': json.loads(row['tool_call']['arguments']),
                        'returned_lines': len(output.get('lines', [])), 'error': output.get('error')})
    answer = json.dumps(result.get('answer', {}), ensure_ascii=False).replace('\u2013', '-').replace('\u2014', '-')
    citations = []
    for match in re.finditer(r'((?:git|source|observation)/[^\s;\]:]+|deployments|build_provenance|evidence_scope)(?::| lines )([0-9]+(?:-[0-9]+)?(?:,\s*[0-9]+(?:-[0-9]+)?)*)', answer):
        document, ranges = match.groups()
        requested = set()
        for part in ranges.split(','):
            bounds = list(map(int, part.split('-')))
            requested.update(range(bounds[0], bounds[-1] + 1))
        citations.append({'document': document, 'range': ranges,
                          'unretrieved_lines': sorted(requested - retrieved.get(document, set()))})
    requests = [r for r in rows if 'payload' in r]
    return {'status': result['status'], 'attempts': len(requests), 'tool_calls': len(queries),
            'api_seconds': round(sum(r['elapsed_seconds'] for r in requests), 3),
            'estimated_micro_usd': sum(r.get('estimated_micro_usd', 0) for r in requests),
            'max_request_bytes': max(len(json.dumps(r['payload'], ensure_ascii=True).encode()) for r in requests),
            'queries': queries, 'citations': citations,
            'citations_with_unretrieved_lines': sum(bool(c['unretrieved_lines']) for c in citations),
            'limitation': 'Retrieved lines do not imply substantive support; semantic review required.'}


if __name__ == '__main__':
    base = Path('experiments/runs')
    results = {arm: audit(base / f'cycle3-iteration24-{arm}-pilot-v2')
               for arm in ('ordinary', 'checklist')}
    left = (base / 'cycle3-iteration24-ordinary-pilot-v2/library.json').read_bytes()
    right = (base / 'cycle3-iteration24-checklist-pilot-v2/library.json').read_bytes()
    results['identical_library_bytes'] = left == right
    out = base / 'cycle3-iteration24-pilot-audit-v1'
    out.mkdir(exist_ok=False)
    (out / 'audit.json').write_text(json.dumps(results, indent=2) + '\n')
    print(json.dumps(results, indent=2))
