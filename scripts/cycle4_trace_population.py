"""Visible-only trace audit of the already-exposed external development population."""
from collections import Counter
import hashlib
import json
from pathlib import Path

from aria.investigation.external_evidence import ExternalEvidence
from aria.investigation.trace_integrity import audit_trace_links


def main():
    root = Path(__file__).resolve().parents[1]
    data = root / 'experiments/external/rootcausebench-native-baselines-v1'
    out = root / 'experiments/runs/cycle4-iteration14-trace-population-v1'
    reports = []
    for number in range(1, 37):
        case = f'case-{number:03d}'
        # Offline census only: larger limit than the unchanged model-facing budget.
        session = ExternalEvidence(data, case, max_calls=1024, max_bytes=8_388_608)
        chunks, offset = [], 0
        while True:
            answer = json.loads(session.request(dict(
                operation='read', file='traces.json', offset=offset, length=4096)))
            if not answer['ok']:
                raise ValueError((case, answer))
            chunks.append(answer['text'])
            if not answer['truncated']:
                break
            offset = answer['next_offset']
        content = ''.join(chunks)
        audit = audit_trace_links(json.loads(content))
        reports.append(dict(case=case, source_sha256=hashlib.sha256(content.encode()).hexdigest(),
                            counts=dict(Counter(r['status'] for r in audit['records'])), audit=audit))
    record_counts, case_counts = Counter(), Counter()
    for report in reports:
        record_counts.update(report['counts'])
        case_counts.update(report['counts'].keys())
    summary = dict(cases=len(reports), record_counts=dict(record_counts),
                   cases_with_status=dict(case_counts),
                   limitations=['Already-exposed development population, not a held-out evaluation.',
                                'Structural consistency is not causal correctness or model efficacy.',
                                'Counts do not estimate production prevalence.',
                                'No missing/cross-trace links repaired; no evaluator labels read.'])
    out.mkdir(exist_ok=False)
    (out / 'audit.json').write_text(json.dumps(reports, indent=2) + '\n')
    (out / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    for source in (Path(__file__), root / 'aria/investigation/trace_integrity.py',
                   root / 'aria/investigation/external_evidence.py'):
        (out / source.name).write_bytes(source.read_bytes())
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
