import json
import pytest
from aria.investigation.observation_pages import ObservationPages, SECTIONS, encode


def sample():
    return {k:[] for k in SECTIONS}


def test_lossless_bounded_unicode_and_immutable():
    original=sample()
    value=['quote" slash\\ emoji😀'*1000]
    original['logs']=value.copy()
    pages=ObservationPages(original)
    original['logs']=[]
    cursor=0
    fragments=[]
    while cursor is not None:
        page=pages.page('logs',cursor,max_bytes=512)
        assert len(encode(page).encode())<=512
        fragments.append(page['fragment'])
        cursor=page['next_offset']
    assert json.loads(''.join(fragments))==value


@pytest.mark.parametrize('offset',[-1,True,1.5,100000])
def test_bad_cursor(offset):
    with pytest.raises(ValueError):
        ObservationPages(sample()).page('logs',offset)


def test_unknown_sections_and_boundaries():
    value=sample()
    value['evaluator']='secret'
    with pytest.raises(ValueError):
        ObservationPages(value)
    pages=ObservationPages(sample())
    with pytest.raises(ValueError):
        pages.page('../checks.json')
    for cap in [True,0,6001]:
        with pytest.raises(ValueError):
            pages.page('logs',max_bytes=cap)
    assert pages.page('logs',2)['next_offset'] is None
