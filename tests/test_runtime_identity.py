import copy
import pytest
from aria.investigation.runtime_identity import runtime_identity


def sample():
    return {'Id': 'full-id', 'Image': 'sha256:image', 'State': {'StartedAt': 'time', 'Running': True},
            'Config': {'Hostname': 'host', 'Env': ['SECRET=not-exported'],
                       'Labels': {'com.docker.compose.service': 'catalog', 'com.docker.compose.project': 'lab'}}}


def test_allowlist():
    value = runtime_identity(sample())
    assert len(value) == 6
    assert value['hostname'] == 'host'
    assert 'SECRET' not in str(value)


@pytest.mark.parametrize('field', ['Id', 'Image', 'Config', 'State'])
def test_missing(field):
    value = sample()
    del value[field]
    with pytest.raises(ValueError):
        runtime_identity(value)


def test_stopped():
    value = copy.deepcopy(sample())
    value['State']['Running'] = False
    with pytest.raises(ValueError):
        runtime_identity(value)
