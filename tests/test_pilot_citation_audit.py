import json
from scripts.audit_cycle3_pilots import audit


def test_both_citation_styles_and_missing_lines(tmp_path):
    (tmp_path / 'result.json').write_text(json.dumps({'status': 'final_report', 'answer': {
        'a': 'observation/runtime:2-3; deployments lines 1-2, 4'}}))
    rows = [{'payload': {}, 'elapsed_seconds': 1, 'estimated_micro_usd': 7},
            {'tool_call': {'arguments': '{}'}, 'tool_result': {
                'document': 'observation/runtime', 'lines': [{'line': 2}, {'line': 3}]}},
            {'tool_call': {'arguments': '{}'}, 'tool_result': {
                'document': 'deployments', 'lines': [{'line': 1}, {'line': 2}]}}]
    (tmp_path / 'trajectory.jsonl').write_text('\n'.join(json.dumps(x) for x in rows))
    result = audit(tmp_path)
    assert len(result['citations']) == 2
    assert result['citations_with_unretrieved_lines'] == 1
    assert result['citations'][1]['unretrieved_lines'] == [4]
