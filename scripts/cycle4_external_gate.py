"""Freeze external development selection and boundary audit without case truth."""
import hashlib
import json
from pathlib import Path
from aria.investigation.external_evidence import ExternalEvidence
from scripts.replicate_rootcausebench_baselines import AUDIT, load_native, edge_cases


def main():
    root = Path(__file__).resolve().parents[1]
    artifact = root / 'experiments/external/rootcausebench-native-baselines-v1'
    out = root / 'experiments/runs/cycle4-iteration11-external-gate-v1'
    cases = ['case-001', 'case-002']
    reports = []
    for case in cases:
        session = ExternalEvidence(artifact, case)
        catalog = json.loads(session.request({'operation': 'catalog'}))
        denied = []
        for filename in ('../../evaluator/' + case + '/ground_truth.json', '../case-003/alert.json', 'README.md'):
            answer = json.loads(session.request({'operation': 'read', 'file': filename, 'offset': 0, 'length': 512}))
            denied.append(answer.get('ok') is False)
        if not all(denied):
            raise ValueError('Evidence boundary failed')
        reports.append({'case': case, 'catalog': catalog, 'denials': denied, 'audit': session.audit})
    # Definitions + synthetic controls only; actual case ground truth is not parsed.
    grader, source = load_native(AUDIT, 'datasets/rootcausebench/ai-agent-registration-missing/tests/test_outputs.py')
    controls = edge_cases(grader)
    out.mkdir(exist_ok=False)
    for name, value in [('boundary.json', reports), ('synthetic-grader-controls.json', controls),
        ('selection.json', {'cases': cases, 'role': 'previously exposed development controls',
            'selection_rule': 'First two opaque IDs, before any new hosted prediction or oracle inspection.',
            'canonical_replication': False, 'case_truth_parsed_in_this_gate': False,
            'input_manifest_sha256': hashlib.sha256((artifact / 'input-freeze.json').read_bytes()).hexdigest()})]:
        (out / name).write_text(json.dumps(value, indent=2) + '\n')
    for path in (Path(__file__), source, root / 'aria/investigation/external_evidence.py'):
        (out / path.name).write_bytes(path.read_bytes())
    print(json.dumps({'cases': cases, 'denied_requests': sum(len(r['denials']) for r in reports),
                      'synthetic_grader_controls': len(controls), 'model_calls': 0}))


if __name__ == '__main__':
    main()
