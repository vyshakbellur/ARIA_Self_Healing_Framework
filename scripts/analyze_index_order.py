"""Verify the first-page-only index permutation and render paired diagnostics."""
import argparse
import copy
import hashlib
import json
from pathlib import Path


def load_run(root):
    read = lambda name: json.loads((root / name).read_text())
    for name, digest in read('status.json')['artifact_hashes'].items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest
    assert hashlib.sha256((root / 'predictions.json').read_bytes()).hexdigest() == read('prediction-freeze.json')['sha256']
    calls = read('calls.json')
    for call in calls:
        assert hashlib.sha256(json.dumps(call['request'], sort_keys=True).encode()).hexdigest() == call['request_sha256']
    return read('spec.json'), read('predictions.json'), read('scores.json'), calls


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--reversed', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    spec_a, pred_a, score_a, calls_a = load_run(args.source)
    spec_b, pred_b, score_b, calls_b = load_run(args.reversed)
    for key in ('cases', 'model', 'digest', 'options', 'schema', 'contract', 'system',
                'indexed', 'prefetch_deployments', 'max_calls', 'max_calls_per_case',
                'max_message_bytes', 'timeout_seconds', 'deadline_seconds', 'input_manifest_sha256'):
        assert spec_a[key] == spec_b[key], key
    assert spec_b['reverse_initial_index'] and not spec_a.get('reverse_initial_index', False)
    rows = []
    assert len(pred_a) == len(pred_b) == len(spec_a['cases'])
    for a, b, sa, sb in zip(pred_a, pred_b, score_a, score_b):
        case = a['case']
        assert b['case'] == sa['case'] == sb['case'] == case
        ca = [c for c in calls_a if c['case'] == case]
        cb = [c for c in calls_b if c['case'] == case]
        matched = False
        if ca and cb:
            initial_a = ca[0]['request']
            initial_b = copy.deepcopy(cb[0]['request'])
            packet = json.loads(initial_b['messages'][1]['content'])
            packet['deployment_index']['result']['entries'].reverse()
            initial_b['messages'][1]['content'] = json.dumps(packet, sort_keys=True)
            assert initial_a == initial_b, 'non-order first-request difference: ' + case
            matched = True
        def details(prediction):
            answer = prediction.get('diagnosis') or {}
            entries = next((e['result']['entries'] for e in prediction.get('delivered', [])
                            if e['result'].get('kind') == 'deployment_index'), [])
            return {'commit': answer.get('root_cause_commit'), 'kind': answer.get('cause_kind'),
                    'first_match': bool(entries and answer.get('root_cause_commit') == entries[0]['commit_sha']),
                    'inspect_change_calls': sum(a['request']['operation'] == 'inspect_change' for a in prediction.get('actions', []))}
        da, db = details(a), details(b)
        rows.append({'case': case, 'initial_request_matched_except_order': matched,
                     'source': da, 'reversed': db,
                     'outcome_changed': (a['status'], da['kind'], da['commit']) != (b['status'], db['kind'], db['commit']),
                     'decision_changed': ((da['kind'], da['commit']) != (db['kind'], db['commit'])) if a.get('diagnosis') and b.get('diagnosis') else None,
                     'source_pass': sa['native_binary_pass'], 'reversed_pass': sb['native_binary_pass'],
                     'correct_both_orders': sa['native_binary_pass'] and sb['native_binary_pass'],
                     'reversed_service_correct': sb['service_correct'], 'reversed_status': b['status']})
    lines = ['# Initial index page order diagnostic', '',
             'Paired development cases; sequential arms, no population/significance or causal-explanation claim.', '',
             '| Case | Changed valid decision (null if missing) | Source first | Reversed first | Source pass | Reversed pass | Correct both | Reversed diff requests |',
             '|---|---|---|---|---|---|---|---:|']
    for row in rows:
        lines.append(f"| {row['case']} | {row['decision_changed']} | {row['source']['first_match']} | {row['reversed']['first_match']} | {row['source_pass']} | {row['reversed_pass']} | {row['correct_both_orders']} | {row['reversed']['inspect_change_calls']} |")
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / 'comparison.json').write_text(json.dumps(rows, indent=2) + '\n')
    (args.output / 'README.md').write_text('\n'.join(lines) + '\n')
    (args.output / 'source.py').write_bytes(Path(__file__).read_bytes())
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
