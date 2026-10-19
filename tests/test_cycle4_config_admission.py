import json
import pytest
from scripts.audit_cycle4_config_capture import expected_response


def response(currency='USD', units=101, nanos=960000000):
    return {'currency': currency, 'status': 200, 'body': json.dumps({'id': 'OLJCESPC7Z',
            'priceUsd': {'currencyCode': currency, 'units': units, 'nanos': nanos}})}


def test_currency_formula_and_control():
    assert expected_response('baseline', response())
    assert expected_response('fault', response())
    assert expected_response('recovery', response('EUR',90,190181335))
    assert not expected_response('baseline', response('EUR',101,960000000))


def test_fault_requires_http_failure_not_transport_loss():
    assert expected_response('fault', {'currency':'EUR','status':500})
    assert not expected_response('fault', response('EUR',90,190181335))
    assert not expected_response('fault', {'currency':'EUR','transport_error':'TimeoutError'})


@pytest.mark.parametrize('row', [{'currency':'USD','status':500}, {'currency':'EUR','status':200,'body':'oops'},
                               {'currency':'JPY','status':200}, {'currency':'USD','status':200,'body':'{}'}])
def test_invalid_healthy(row):
    assert not expected_response('baseline', row)
