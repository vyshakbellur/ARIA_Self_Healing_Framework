import pytest
from scripts.cycle4_external_hosted import route, valid_answer, payload
from scripts.cycle3_agent_pilot import validate_payload
from aria.investigation.external_pilot import native_answer


class Session:
    def request(self, args):
        import json
        return json.dumps(args)


def test_route_exact_fields():
    assert route(Session(),dict(operation='read',file='alert.json',offset=0,length=5,query='')) == dict(operation='read',file='alert.json',offset=0,length=5)
    with pytest.raises(ValueError):
        route(Session(),dict(operation='read',file='alert.json',offset=0,length=5,query='unexpected'))


def test_no_code_not_unknown():
    answer=dict(cause_kind='no_code',root_cause_commit=None,first_failing_service='a',blast_radius=[],remediation='config-revert',explanation='x',evidence=[],next_verification='x')
    assert valid_answer(answer) and native_answer(answer)['root_cause_commit']=='none'
    answer['cause_kind']='unknown'
    assert valid_answer(answer) and native_answer(answer)['root_cause_commit'] is None
    answer['cause_kind']='code'
    assert not valid_answer(answer)
    assert not valid_answer(None)


def test_payload_limits_and_final():
    validate_payload(payload([]))
    assert 'tools' not in payload([],True)
    with pytest.raises(ValueError):
        validate_payload(payload([{'role':'user','content':'x'*61000}]))
