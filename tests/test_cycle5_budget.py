import pytest
from aria.experiments.paid_budget import initialize, reserve, settle, summary


def test_floor_and_case_cap_atomic(tmp_path):
    path = tmp_path/'budget.sqlite'
    initialize(path)
    reserve(path,'prior',2720835)
    settle(path,'prior',2140835)
    reserve(path,'unknown',130000)
    options = dict(minimum_remaining=1500000,scope_prefix='case-01-',scope_cap=600000)
    reserve(path,'case-01-1',350000,**options)
    with pytest.raises(RuntimeError):
        reserve(path,'case-01-2',350000,**options)
    settle(path,'case-01-1',100000)
    reserve(path,'case-01-2',350000,**options)
    reserve(path,'case-02-1',350000,minimum_remaining=1500000,scope_prefix='case-02-',scope_cap=600000)
    before = summary(path)
    with pytest.raises(RuntimeError):
        reserve(path,'other',500000,minimum_remaining=1500000)
    assert summary(path) == before


@pytest.mark.parametrize('options', [dict(minimum_remaining=-1),dict(scope_cap=1),
    dict(scope_prefix='x'),dict(scope_prefix='other',scope_cap=1),
    dict(scope_prefix='',scope_cap=1),dict(scope_prefix='x',scope_cap=True)])
def test_invalid_policy(tmp_path, options):
    path=tmp_path/'b.sqlite';initialize(path)
    with pytest.raises(ValueError):
        reserve(path,'x1',1,**options)
    assert summary(path)['remaining_micro_usd']==5000000
