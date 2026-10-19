"""Isolated two-path development lab; slot labels never imply agent ground truth."""
from copy import deepcopy

SLOTS = ('slot-a', 'slot-b')


def make_overlay(base, images):
    if len(images) != 2 or len(set(images)) != 2:
        raise ValueError('Two distinct image identities required')
    services = {}
    for slot, port, image in zip(SLOTS, (18081, 18082), images):
        catalog = deepcopy(base['services']['product-catalog'])
        catalog.update(image=image, pull_policy='never')
        catalog.pop('build', None)
        catalog.pop('container_name', None)
        catalog.pop('ports', None)
        frontend = deepcopy(base['services']['frontend'])
        frontend.pop('container_name', None)
        frontend.pop('build', None)
        frontend['pull_policy'] = 'never'
        frontend['environment']['PRODUCT_CATALOG_ADDR'] = f'catalog-{slot}:3550'
        frontend['ports'] = [{'target': 8080, 'published': str(port), 'host_ip': '127.0.0.1', 'protocol': 'tcp'}]
        frontend['depends_on'] = {f'catalog-{slot}': {'condition': 'service_started'}}
        services[f'catalog-{slot}'] = catalog
        services[f'frontend-{slot}'] = frontend
    return {'services': services}


def classify_identity(hostname, records):
    """Exact observed hostname matching; ambiguity/missingness is not exclusion."""
    if not isinstance(hostname, str) or not hostname:
        return {'status': 'unknown'}
    matches = [r for r in records if r.get('hostname') == hostname]
    if len(matches) != 1:
        return {'status': 'ambiguous' if matches else 'unknown'}
    if not matches[0].get('container_id') or not matches[0].get('image_id'):
        return {'status': 'unknown'}
    return {'status': 'observed_association', 'container_id': matches[0]['container_id'],
            'image_id': matches[0]['image_id']}
