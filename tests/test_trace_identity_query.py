import json
import pytest
from aria.investigation.trace_identity_query import TraceIdentityQuery


def sample(host='a', runtime=None):
    return {'spans': [{'resource': {'host.name': host}, 'span': {'traceId': 't', 'spanId': str(i)}}
                      for i in range(20)],
            'runtime': runtime if runtime is not None else [{'hostname': 'a', 'image_id': 'i'}]}


def test_paging_preserves_all_matches_and_pointers():
    original = sample()
    query = TraceIdentityQuery(original)
    original['spans'].clear()
    cursor, records = 0, []
    while cursor is not None:
        page = query.query('t', cursor, 1024)
        assert len(json.dumps(page, ensure_ascii=True).encode()) <= 1024
        records.extend(page['records'])
        cursor = page['next_offset']
    assert [r['source_pointer'] for r in records] == [f'/spans/{i}' for i in range(20)]
    assert all(r['association'] == 'unique_observed_match' for r in records)


@pytest.mark.parametrize('host,runtime,status', [
    ('', [{'hostname': ''}], 'unknown'), ('a', [], 'unknown'),
    ('a', [{'hostname': 'a'}, {'hostname': 'a'}], 'ambiguous')])
def test_no_invented_or_first_match_resolution(host, runtime, status):
    assert TraceIdentityQuery(sample(host, runtime)).query('t')['records'][0]['association'] == status


def test_unknown_trace_and_invalid_bounds():
    query = TraceIdentityQuery(sample())
    assert query.query('missing')['total_matches'] == 0
    for offset in [-1, True, 21]:
        with pytest.raises(ValueError):
            query.query('t', offset)
    with pytest.raises(ValueError):
        query.query('t', max_bytes=6001)


def test_oversized_record_not_silently_truncated():
    data = sample()
    data['spans'][0]['resource']['host.name'] = 'x' * 7000
    with pytest.raises(ValueError, match='no truncation'):
        TraceIdentityQuery(data).query('t')
