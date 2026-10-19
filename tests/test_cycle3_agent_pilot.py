import pytest
from scripts.cycle3_agent_pilot import validate_payload, validate_answer, FIELDS
from scripts.cycle3_agent_pilot import make_payload, should_finalize, admit_tool_result


def valid_payload():
    return dict(model='gpt-6-sol', store=False, service_tier='default', max_output_tokens=2048)


def test_request_bound():
    validate_payload(valid_payload())
    with pytest.raises(ValueError):
        validate_payload({**valid_payload(), 'input': 'x' * 60000})


@pytest.mark.parametrize('field,value', [('store', True), ('model', 'other'), ('service_tier', 'fast'), ('max_output_tokens', 4096)])
def test_configuration_guard(field, value):
    with pytest.raises(ValueError):
        validate_payload({**valid_payload(), field: value})


def test_answer_structure_not_correctness():
    answer = {k: [] if k in {'affected_instances', 'evidence', 'uncertainties'} else '' for k in FIELDS}
    assert validate_answer(answer)
    assert not validate_answer(None)
    assert not validate_answer({**answer, 'evidence': ['ok', 1]})
    assert not validate_answer({**answer, 'extra': True})


def test_final_headroom_and_no_history_loss():
    history = [{'role': 'user', 'content': 'x' * 37000}]
    assert should_finalize(history, 3)
    final = make_payload(history, True)
    assert 'tools' not in final
    assert final['input'][0] == history[0]
    validate_payload(final)
    assert not should_finalize([], 1)
    assert should_finalize([], 10)


def test_oversized_result_rejected_explicitly():
    history = [{'role': 'user', 'content': 'x' * 53000}]
    entry = admit_tool_result(history, 'call1', {'data': 'x' * 5500})
    assert 'content not returned' in entry['output']
    validate_payload(make_payload(history + [entry], True))


def test_result_with_capacity_kept():
    import json
    result = {'lines': [{'line': 1, 'text': 'evidence'}]}
    assert json.loads(admit_tool_result([], 'call1', result)['output']) == result
