import json
import pytest
from aria.investigation.commit_records import CommitRecords


def row(n=1, **extra):
    return dict(sha=f'{n:040x}', timestamp='2026-01-01T00:00:00Z', files_changed=['a.py'], **extra)


def test_unicode_span_and_missing_diff():
    source = json.dumps([row(message='é😀'), row(2, diff='+fix')], ensure_ascii=False, indent=2)
    idx = CommitRecords(source)
    for entry in idx.page()['records']:
        result = idx.record(entry['sha'])
        assert result['text'] == source[entry['start']:entry['end']]
        assert json.loads(result['text'])['sha'] == entry['sha']
    assert not idx.record(row()['sha'])['has_diff']
    assert idx.record(row(2)['sha'])['has_diff']


def test_paging_and_no_mutation():
    idx = CommitRecords(json.dumps([row(n) for n in range(23)]))
    seen, cursor = [], 0
    while cursor is not None:
        page = idx.page(cursor)
        seen.extend(x['sha'] for x in page['records'])
        cursor = page['next_offset']
    assert seen == [row(n)['sha'] for n in range(23)]
    page = idx.page(); page['records'][0]['files_changed'].append('mutated')
    # Returned metadata must not mutate the index's internal representation.
    assert idx.page()['records'][0]['files_changed'] == ['a.py']


@pytest.mark.parametrize('source', ['{}', '[', '[{},]', '[] junk',
    json.dumps([row(), row()]), json.dumps([row(ground_truth='secret')]),
    '[{"sha":"' + 'a'*40 + '","sha":"' + 'b'*40 + '"}]',
    json.dumps([row(diff=42)])])
def test_reject_invalid(source):
    with pytest.raises(ValueError): CommitRecords(source)


@pytest.mark.parametrize('offset,limit', [(-1,1),(True,1),(0,11),(0,False),(2,1)])
def test_invalid_page(offset, limit):
    with pytest.raises(ValueError): CommitRecords('[]').page(offset,limit)


def test_empty_unknown_and_prefix():
    idx = CommitRecords('[]')
    assert idx.page()['next_offset'] is None
    assert idx.record('a'*40)['found'] is False
    with pytest.raises(ValueError): idx.record('a'*7)


def test_size_bound():
    idx = CommitRecords(json.dumps([row(diff='x'*9000)]))
    with pytest.raises(ValueError): idx.record(row()['sha'])
    assert idx.page()['records'][0]['has_diff']


def test_null_diff_is_missing_not_fabricated():
    idx = CommitRecords(json.dumps([row(diff=None)]))
    result = idx.record(row()['sha'])
    assert not result['has_diff']
    assert json.loads(result['text'])['diff'] is None
