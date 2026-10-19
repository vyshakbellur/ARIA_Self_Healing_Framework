import pytest
from scripts.cycle3_openai_contract import validate_answer, validate_payload


def test_bounds():
    base = {'model': 'gpt-6-sol', 'store': False, 'max_output_tokens': 1024}
    validate_payload(base)
    for extra in [{'model': 'other'}, {'store': True}, {'max_output_tokens': 2048}, {'input': 'a'*16001}]:
        with pytest.raises(ValueError):
            validate_payload({**base, **extra})


def test_answer_contract():
    good = {'blame_recent_commit': False, 'root_cause_known': False,
            'evidence_ids': ['E1', 'E2'], 'next_check': 'Inspect configuration history'}
    assert validate_answer(good)
    for extra in [{'blame_recent_commit': 'false'}, {'evidence_ids': ['invented']},
                  {'next_check': ''}, {'unexpected': True}]:
        assert not validate_answer({**good, **extra})
