from scripts.smoke_hosted_access import safe_error_codes


def test_known_codes_only():
    assert safe_error_codes({'error': {'code': 'insufficient_quota',
                                      'message': 'private value'}}) == {
        'error_code': 'insufficient_quota'}
    assert safe_error_codes({'error': {'status': 'UNAVAILABLE'}}) == {
        'error_status': 'UNAVAILABLE'}


def test_arbitrary_content_never_logged():
    for body in [None, [], 'secret', {'error': 'secret'},
                 {'error': {'code': 'secret', 'type': ['secret'], 'status': 503}}]:
        assert safe_error_codes(body) == {}
