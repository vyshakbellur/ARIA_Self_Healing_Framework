"""Reconcile archived variants without inference or modifying historical runs."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    paths = [ROOT / 'experiments/runs' / name / 'results.jsonl' for name in
             ('canonical-baro-v1', 'summary-order-diagnostics-v2')]
    tables = []
    for path in paths:
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        table = {(r['case_id'], r['method']): r for r in rows}
        assert len(table) == len(rows), 'duplicate case/method'
        tables.append(table)
    old, new = tables
    assert len(old) == 800 and len(new) == 2000
    ids = sorted({case for case, _ in old})
    assert len(ids) == 400 and set(ids) == {case for case, _ in new}
    fields = ('input_sha256', 'input_metrics', 'status', 'predicted_service',
              'ranked_metrics', 'ranked_services', 'service_correct',
              'telemetry_context_sha256')
    mappings = [('baro_all_candidate_metrics', 'all_original'),
                ('baro_prompt20_metric_series', 'selected_ranked')]
    for source, target in mappings:
        for case in ids:
            for field in fields:
                assert old[case, source][field] == new[case, target][field], (case, field)
    changes = []
    for case in ids:
        a, b = new[case, 'selected_original'], new[case, 'selected_ranked']
        assert set(a['input_metrics']) == set(b['input_metrics'])
        if a['predicted_service'] != b['predicted_service']:
            changes.append({'case_id': case, 'original': a['predicted_service'],
                            'ranked': b['predicted_service'],
                            'original_correct': a['service_correct'],
                            'ranked_correct': b['service_correct'],
                            'nonfinite': bool(a['tie_audit']['nonfinite_score_metrics'])})
    result = {
        'source_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in paths},
        'mapping': dict(mappings), 'matched_rows': 800, 'compared_fields': fields,
        'correct_by_method': {m: sum(r['service_correct'] for (_, method), r in new.items()
                                    if method == m) for m in sorted({m for _, m in new})},
        'selected_order_prediction_changes': changes,
        'conclusion': 'Archived selected20 equals selected_ranked, not selected_original.'}
    out = ROOT / 'experiments/runs/cycle5-iteration25-baro-reconciliation-v1'
    out.mkdir(exist_ok=False)
    (out / 'summary.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items()
                      if k != 'selected_order_prediction_changes'}, indent=2))
    print('Changed selected-order predictions:', len(changes))


if __name__ == '__main__':
    main()
