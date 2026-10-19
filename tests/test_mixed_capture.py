from copy import deepcopy
from aria.investigation.mixed_capture import make_overlay, classify_identity


def test_overlay_no_mutation_and_neutral_service_identity():
    base = {'services': {'product-catalog': {'environment': {'OTEL_SERVICE_NAME': 'product-catalog'}},
                         'frontend': {'environment': {'OTEL_SERVICE_NAME': 'frontend'}}}}
    original = deepcopy(base)
    overlay = make_overlay(base, ['image1', 'image2'])['services']
    assert base == original
    assert len(overlay) == 4
    for slot in ('slot-a', 'slot-b'):
        assert overlay['catalog-'+slot]['environment']['OTEL_SERVICE_NAME'] == 'product-catalog'
        assert overlay['frontend-'+slot]['ports'][0]['host_ip'] == '127.0.0.1'
        assert overlay['frontend-'+slot]['environment']['PRODUCT_CATALOG_ADDR'] == 'catalog-'+slot+':3550'


def test_identity_missing_ambiguous_and_positive():
    row = {'hostname': 'abc', 'container_id': 'full', 'image_id': 'sha256:x'}
    assert classify_identity('abc', [row])['status'] == 'observed_association'
    assert classify_identity('abc', [row, row])['status'] == 'ambiguous'
    assert classify_identity(None, [row])['status'] == 'unknown'
    assert classify_identity('ab', [row])['status'] == 'unknown'
    assert classify_identity('other', [row])['status'] == 'unknown'
    assert classify_identity('abc', [{'hostname':'abc'}])['status'] == 'unknown'
