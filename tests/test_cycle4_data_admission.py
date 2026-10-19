import json
from scripts.audit_cycle4_data_capture import expected_response


def test_same_http_success_different_business_result():
    row = dict(product='OLJCESPC7Z', status=200, body=json.dumps(dict(id='OLJCESPC7Z', priceUsd=dict(currencyCode='USD', units=10100, nanos=960000000))))
    assert expected_response('fault', row)
    assert not expected_response('baseline', row)
    assert not expected_response('recovery', row)


def test_invalid_success_body_not_admitted():
    for body in ('[]', 'null', '{}', 'bad'):
        assert not expected_response('fault', dict(product='OLJCESPC7Z', status=200, body=body))
