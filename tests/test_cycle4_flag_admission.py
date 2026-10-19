import json
from scripts.audit_cycle4_flag_capture import response_pass, TARGET


def test_business_price_not_just_http200():
    row = {'product': TARGET, 'status': 200, 'body': json.dumps({'id': TARGET,
        'priceUsd': {'currencyCode':'USD','units':101,'nanos':960000000}})}
    assert response_pass('baseline', row)
    assert response_pass('recovery', row)
    row['body'] = row['body'].replace('101', '10100')
    assert not response_pass('recovery', row)


def test_transport_failure_not_fault_success():
    assert response_pass('fault', {'product': TARGET, 'status':500})
    assert not response_pass('fault', {'product': TARGET, 'status':500, 'transport_error':'timeout'})
    assert not response_pass('baseline', {'product': TARGET, 'status':500})
    assert not response_pass('recovery', {'product': TARGET, 'status':200, 'body':'invalid'})
