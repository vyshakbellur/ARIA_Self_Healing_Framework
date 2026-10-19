import json
import pytest
from aria.investigation.pilot_library import PilotLibrary
from scripts.cycle3_agent_pilot import load_data_view


def prepare_view(tmp_path):
    library = PilotLibrary({'observation/requests': '[]', 'observation/limitations': '[]'})
    for name, value in [('library.json', library._docs), ('catalog.json', library.catalog()),
                        ('observation.json', {'requests': [], 'limitations': []})]:
        (tmp_path / name).write_text(json.dumps(value))


def test_frozen_load(tmp_path):
    prepare_view(tmp_path)
    library, observation = load_data_view(tmp_path)
    assert observation['requests'] == []
    assert library.retrieve('read', 'observation/requests', 1, '')['lines'][0]['text'] == '[]'


def test_observation_mismatch(tmp_path):
    prepare_view(tmp_path)
    (tmp_path / 'observation.json').write_text('{"requests": [1]}')
    with pytest.raises(ValueError):
        load_data_view(tmp_path)


def test_library_tamper(tmp_path):
    prepare_view(tmp_path)
    (tmp_path / 'library.json').write_text('{"observation/requests": ["[1]"]}')
    with pytest.raises(ValueError):
        load_data_view(tmp_path)
