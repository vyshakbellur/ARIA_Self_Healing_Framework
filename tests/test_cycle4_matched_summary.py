import pytest
from scripts.summarize_cycle4_matched import aggregate


def row(arm,case,correct,cause='code'):
    return dict(arm=arm,case=case,exact_commit=correct,cause_kind=cause,
                status='final_report',service_correct=True,final_tools_available=False,
                attempts=4,estimated_micro_usd=100)


def test_abstention_is_not_wrong_blame_or_correct_and_discordance_is_paired():
    result=aggregate([row('ordinary','a',True),row('checklist','a',False,'unknown'),
                      row('ordinary','b',False,'unknown'),row('checklist','b',True)])
    assert result['paired_exact_commit']==dict(both_correct=0,ordinary_only=1,checklist_only=1,neither_correct=0)
    for arm in result['arms'].values():
        assert arm['incidents']==2
        assert arm['exact_commit']==arm['abstentions']==1
        assert arm['wrong_code_attributions']==0


def test_duplicates_fail_closed():
    with pytest.raises(ValueError):
        aggregate([row('ordinary','a',True)]*2)


def test_missing_pairs_fail_closed():
    with pytest.raises(ValueError):
        aggregate([row('ordinary','a',True),row('checklist','b',True)])
