import json
import pytest
from aria.investigation.pilot_library import PilotLibrary


def test_read_lossless_and_bounded():
    text = '\n'.join('quoted" unicode😀 ' + str(i) for i in range(300))
    library = PilotLibrary({'a': text})
    cursor, result = 1, []
    while cursor is not None:
        page = library.retrieve('read', 'a', cursor, '')
        assert len(json.dumps(page, ensure_ascii=True).encode()) <= 6000
        result.extend(x['text'] for x in page['lines'])
        cursor = page['next_line']
    assert '\n'.join(result) == text


def test_literal_search_and_pagination():
    library = PilotLibrary({'a': '\n'.join('[x]' if i % 2 else 'y' for i in range(150))})
    first = library.retrieve('search', 'a', 1, '[x]')
    second = library.retrieve('search', 'a', first['next_line'], '[x]')
    assert len(first['lines']) + len(second['lines']) == 75
    assert second['next_line'] is None


@pytest.mark.parametrize('args', [
    ('read', '../checks.json', 1, ''), ('execute', 'a', 1, ''),
    ('read', 'a', True, ''), ('read', 'a', 0, ''), ('read', 'a', 3, ''),
    ('search', 'a', 1, ''), ('search', 'a', 1, 'x' * 201)])
def test_bad_access(args):
    with pytest.raises(ValueError):
        PilotLibrary({'a': 'test'}).retrieve(*args)


def test_oversized_line_fails_closed():
    with pytest.raises(ValueError, match='no truncation'):
        PilotLibrary({'a': 'x' * 10000}).retrieve('read', 'a', 1, '')
