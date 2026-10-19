import json

import pytest

from scripts.cycle4_external_hosted import reject_excess_batch


def calls(n=5):
    return [{'type': 'function_call', 'call_id': f'call-{i}', 'name': 'evidence',
             'arguments': '{}'} for i in range(n)]


def test_rejects_every_call_without_mutating_history():
    history = calls()
    original = list(history)
    outputs = reject_excess_batch(history, history)
    assert history == original
    assert [x['call_id'] for x in outputs] == [x['call_id'] for x in history]
    assert all(json.loads(x['output'])['ok'] is False for x in outputs)
    assert all('No evidence read' in x['output'] for x in outputs)


@pytest.mark.parametrize('bad_id', [None, '', 3, 'x' * 257, 'call-1'])
def test_invalid_or_duplicate_id_fails_closed(bad_id):
    batch = calls()
    batch[0]['call_id'] = bad_id
    with pytest.raises(ValueError):
        reject_excess_batch(batch, [])


def test_previous_id_cannot_be_reused():
    with pytest.raises(ValueError):
        reject_excess_batch(calls(), [{'type': 'function_call_output', 'call_id': 'call-0'}])


def test_final_turn_cannot_recover():
    with pytest.raises(ValueError):
        reject_excess_batch(calls(), [], final=True)


def test_context_bound_includes_all_rejections():
    with pytest.raises(ValueError):
        reject_excess_batch(calls(), [{'role': 'user', 'content': 'x' * 58000}])


def test_normal_batch_not_rejected():
    with pytest.raises(ValueError):
        reject_excess_batch(calls(3), [])


@pytest.mark.parametrize('recover,expected_attempts', [(False, 1), (True, 10)])
def test_runner_recovery_is_opt_in_bounded_and_never_reads_rejected_calls(tmp_path, monkeypatch, recover, expected_attempts):
    from scripts import cycle4_external_hosted as runner
    reads = []
    reservations = []

    class Evidence:
        audit = []

        def __init__(self, *args, **kwargs):
            pass

        def request(self, action):
            reads.append(action)
            return '{}'

    class Response:
        status_code = 200

        def json(self):
            batch = calls()
            for item in batch:
                item['call_id'] += f'-turn-{len(reservations)}'
            return {'status': 'completed', 'output': batch,
                    'usage': {'input_tokens': 1, 'output_tokens': 1}}

    monkeypatch.setattr(runner, 'ExternalEvidence', Evidence)
    monkeypatch.setattr(runner, 'summary', lambda _: {'remaining_micro_usd': 5_000_000})
    monkeypatch.setattr(runner, 'reserve', lambda *args: reservations.append(args))
    monkeypatch.setattr(runner, 'settle', lambda *args: None)
    monkeypatch.setattr(runner.requests, 'post', lambda *args, **kwargs: Response())
    result = runner.run_case('case-test', 'test-only', tmp_path / 'run',
                             recover_excess_tools=recover,
                             request_tag='checklist' if recover else 'v1',
                             prompt='Test contract: ' if recover else None)
    assert result['attempts'] == len(reservations) == expected_attempts
    assert result['status'] == 'tool_cap'
    assert result['tool_calls'] == 0
    assert len(reads) == 2  # Catalog and initial alert only.
    rows = [json.loads(line) for line in (tmp_path / 'run/trajectory.jsonl').read_text().splitlines()]
    assert rows[0]['request_id'] == ('cycle4-i12-case-test-checklist-1' if recover else 'cycle4-i12-case-test-v1-1')
    assert rows[0]['payload']['input'][0]['content'].startswith('Test contract: ' if recover else runner.PROMPT)
    assert sum('rejected_tool_batch' in row for row in rows) == (9 if recover else 0)


def test_matched_prompts_share_contract_and_differ_only_in_checklist():
    from scripts.cycle4_external_matched import arm_prompt, CONTRACT, CHECKLIST
    from scripts.cycle4_external_hosted import PROMPT
    assert arm_prompt('ordinary') == CONTRACT + PROMPT
    assert arm_prompt('checklist') == CONTRACT + CHECKLIST + PROMPT
    with pytest.raises(ValueError):
        arm_prompt('other')


def test_expansion_preserves_pairing_and_alternates_order():
    from scripts.cycle4_external_matched import paired_order
    assert paired_order(['a','b','c']) == [['a','ordinary'],['a','checklist'],
        ['b','checklist'],['b','ordinary'],['c','ordinary'],['c','checklist']]
    for cases in ([], ['a','a']):
        with pytest.raises(ValueError):
            paired_order(cases)
