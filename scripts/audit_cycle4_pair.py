"""Offline access/projection audit; final causal claims still require review."""
import json
import argparse
import re
from pathlib import Path
from scripts.audit_cycle3_pilots import audit


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', action='store_true')
    args = parser.parse_args()
    base = Path('experiments/runs')
    report = {}
    libraries = []
    observations = []
    for arm in ('ordinary', 'checklist'):
        root = base / (f'cycle4-iteration10-{arm}-data-v1' if args.data else f'cycle4-iteration3-{arm}-structured-v1')
        report[arm] = audit(root)
        observation = json.loads((root / 'observation.json').read_text())
        rows = [json.loads(line) for line in (root / 'trajectory.jsonl').read_text().splitlines()]
        pointers = set()
        traces = []
        for row in rows:
            if row.get('tool_call', {}).get('name') != 'trace_identity':
                continue
            output = row['tool_result']
            traces.append(output['trace_id'])
            for record in output['records']:
                pointer = record['source_pointer']
                raw = observation['spans'][int(pointer.split('/')[-1])]
                assert raw['resource'] == record['resource']
                assert all(raw['span'][k] == v for k, v in record['span'].items())
                pointers.add(pointer)
                for candidate in record['runtime_candidates']:
                    p = candidate['source_pointer']
                    assert observation['runtime'][int(p.split('/')[-1])] == {k:v for k,v in candidate.items() if k != 'source_pointer'}
                    pointers.add(p)
        answer = json.dumps(json.loads((root / 'result.json').read_text()).get('answer', {}))
        cited = set(re.findall(r'/(?:spans|runtime)/\d+', answer))
        report[arm].update(structured_traces=traces, cited_pointers=sorted(cited),
                           unread_pointers=sorted(cited - pointers), raw_projection_exact=True)
        libraries.append((root / 'library.json').read_bytes())
        observations.append((root / 'observation.json').read_bytes())
    report['identical_library'] = libraries[0] == libraries[1]
    report['identical_observation'] = observations[0] == observations[1]
    out = base / ('cycle4-iteration10-audit-v1' if args.data else 'cycle4-iteration3-audit-v1')
    out.mkdir(exist_ok=False)
    (out / 'audit.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k:{a:b for a,b in v.items() if a not in ('queries','citations')} if isinstance(v,dict) else v
                      for k,v in report.items()}, indent=2))


if __name__ == '__main__':
    main()
