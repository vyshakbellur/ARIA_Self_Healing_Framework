import json
from types import SimpleNamespace
import pytest
from scripts import cycle5_ordinary_baselines as runner
from aria.experiments.paid_budget import initialize,summary
from aria.investigation.pilot_library import PilotLibrary


@pytest.fixture
def configured(tmp_path,monkeypatch):
    budget=tmp_path/'budget.sqlite';initialize(budget)
    monkeypatch.setattr(runner,'BUDGET',budget)
    monkeypatch.setattr(runner,'OUT',tmp_path)
    monkeypatch.setattr(runner,'load_data_view',lambda _: (PilotLibrary({'evidence':'text'}),{}))
    monkeypatch.setattr(runner,'TraceIdentityQuery',lambda _: None)
    return tmp_path,budget


def test_final_and_settlement(configured,monkeypatch):
    root,budget=configured
    answer=dict(first_failing_service='catalog',remediation='verify',explanation='unknown',next_verification='read',
        cause_kind='unknown',root_cause_commit=None,blast_radius=[],evidence=[])
    raw=dict(status='completed',usage=dict(input_tokens=10,output_tokens=10),
        output=[dict(type='message',content=[dict(type='output_text',text=json.dumps(answer))])])
    monkeypatch.setattr(runner.requests,'post',lambda *a,**kw:SimpleNamespace(status_code=200,json=lambda:raw))
    result=runner.run_case('case-01','FAKE_SECRET')
    assert result['status']=='final_report' and result['attempts']==1
    assert summary(budget)['actual_micro_usd']==125
    assert 'FAKE_SECRET' not in (root/'case-01/trajectory.jsonl').read_text()


def test_unknown_failure_no_retry(configured,monkeypatch):
    root,budget=configured
    calls=[]
    def fail(*a,**kw):
        calls.append(1)
        raise runner.requests.Timeout('do not serialize exception')
    monkeypatch.setattr(runner.requests,'post',fail)
    result=runner.run_case('case-01','FAKE_SECRET')
    assert len(calls)==1 and result['status']=='provider_or_accounting_failure'
    assert summary(budget)['unsettled_reserved_micro_usd']==350000


def test_budget_refusal_before_network(configured,monkeypatch):
    root,budget=configured
    runner.reserve(budget,'prior',3300000)
    monkeypatch.setattr(runner.requests,'post',lambda *a,**kw:pytest.fail('network must not execute'))
    result=runner.run_case('case-01','FAKE_SECRET')
    assert result['attempts']==0 and result['status']=='request_or_budget_bound'


def test_retrieval_only_payload_and_prefix_validation(configured):
    body=runner.payload([],trace_enabled=False)
    assert [t['name'] for t in body['tools']]==['retrieve']
    assert 'tools' not in runner.payload([],True,trace_enabled=False)
    with pytest.raises(ValueError):runner.run_case('case-03','FAKE',request_prefix='old-budget')
