import copy
import pytest
from aria.investigation.trace_integrity import audit_trace_links


def row(trace='t', span='child', parent='root'):
    return dict(trace_id=trace,span_id=span,parent_id=parent)


def statuses(rows):
    return [r['status'] for r in audit_trace_links(rows)['records']]


def test_same_trace_and_input_unchanged():
    rows=[row(span='root',parent=None),row()]; original=copy.deepcopy(rows)
    assert statuses(rows)==['declared_root','same_trace_parent_observed']
    assert rows==original


def test_cross_trace_not_repaired():
    result=audit_trace_links([row(span='root',parent=None),row(trace='same')])
    assert result['records'][1]['status']=='cross_trace_candidates_only'
    assert result['records'][1]['same_trace_candidates']==[]


def test_ambiguity():
    assert statuses([row(span='root',parent=None),row(span='root',parent=None),row()])[-1]=='ambiguous_parent'


def test_reused_span_id_other_trace_not_ambiguity():
    assert statuses([row(span='root',parent=None),row(trace='other',span='root',parent=None),row()])[-1]=='same_trace_parent_observed'


def test_cycle_and_self():
    assert statuses([row(span='a',parent='b'),row(span='b',parent='a')])==['parent_cycle','parent_cycle']
    assert statuses([row(span='a',parent='a')])==['self_parent']


def test_missing_is_not_root():
    assert statuses([row(parent='absent'),{'trace_id':'t','span_id':'x'},row(trace='')])==['parent_not_observed','parent_unspecified','missing_identity']


def test_duplicate_child_does_not_resolve():
    assert statuses([row(span='root',parent=None),row(),row()])[-1]=='duplicate_child_identity'


@pytest.mark.parametrize('value',[{},[None]])
def test_bad_shape(value):
    with pytest.raises(ValueError): audit_trace_links(value)
