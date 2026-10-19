import pytest
from scripts.cycle4_config_capture import overlay, public_identity, GOOD, BAD


def test_only_frontend_currency_endpoint_changes():
    for endpoint in (GOOD, BAD):
        assert overlay(endpoint) == {'services': {'frontend': {'environment': {'CURRENCY_ADDR': endpoint}}}}
    with pytest.raises(ValueError): overlay('external.example:443')


def info():
    return {'Id': 'id', 'Image': 'image', 'Config': {'Hostname': 'host',
            'Labels': {'com.docker.compose.service': 'frontend', 'com.docker.compose.project': 'aria-otel'},
            'Env': ['CURRENCY_ADDR='+GOOD, 'OTHER=value']}, 'State': {'Running': True, 'StartedAt': 'time'}}


def test_only_selected_environment_is_exposed():
    result = public_identity(info())
    assert result['currency_addr'] == GOOD
    assert 'Env' not in result and 'OTHER' not in str(result)


def test_ambiguous_endpoint_rejected():
    value = info(); value['Config']['Env'].append('CURRENCY_ADDR='+BAD)
    with pytest.raises(ValueError): public_identity(value)
