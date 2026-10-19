import copy
import hashlib
import json

import pytest

from aria.investigation.reviewed_bundle import build_bundle, validate_window


@pytest.fixture
def export(tmp_path):
    revision = 'a' * 40
    name = 'src/product-catalog/main.go'
    artifact = f'source/{revision}/{name}'
    raw = b'package main\n'
    digest = hashlib.sha256(raw).hexdigest()
    target = tmp_path / artifact
    target.parent.mkdir(parents=True)
    target.write_bytes(raw)
    (tmp_path / 'reviewed.diff').write_bytes(b'diff\n')
    manifest = {'files': [dict(revision=revision, path=name, artifact=artifact,
        bytes=len(raw), sha256=digest, role='build_correlated_catalog_source')],
        'history': [dict(revision=revision, parents=[], subject='original subject', evaluator='SECRET')],
        'diff_sha256': hashlib.sha256(b'diff\n').hexdigest()}
    (tmp_path / 'manifest.json').write_text(json.dumps(manifest))
    (tmp_path / 'evaluator.json').write_text('SECRET')
    builds = [dict(revision=revision, variant='SECRET', source_hashes={'main.go': digest},
                   image_inspect={'Id': 'image', 'Env': 'SECRET'})]
    return tmp_path, builds


def test_projected_public_fields_and_no_mutation(export):
    root, builds = export
    obs = {'limitations': [], 'requests': []}
    before = copy.deepcopy(obs)
    library, projected = build_bundle(obs, root, builds)
    assert 'SECRET' not in json.dumps(library._docs)
    assert obs == before
    assert projected['limitations']
    assert 'original subject' in json.dumps(library._docs)


@pytest.mark.parametrize('kind', ['source', 'diff', 'build', 'path', 'duplicate'])
def test_corrupt_export_rejected(export, kind):
    root, builds = export
    manifest = json.loads((root / 'manifest.json').read_text())
    if kind == 'source':
        (root / manifest['files'][0]['artifact']).write_text('wrong')
    elif kind == 'diff':
        (root / 'reviewed.diff').write_text('wrong')
    elif kind == 'build':
        builds[0]['source_hashes']['main.go'] = 'wrong'
    elif kind == 'path':
        manifest['files'][0]['path'] = '../evaluator.json'
    else:
        manifest['files'].append(manifest['files'][0])
    (root / 'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError):
        build_bundle({'limitations': []}, root, builds)


def observation():
    return {'window': {'start': '1970-01-01T00:00:01+00:00', 'end': '1970-01-01T00:00:03+00:00'},
        'requests': [{'at': '1970-01-01T00:00:02+00:00', 'trace_id': 't'}],
        'spans': [{'span': {'traceId': 't', 'startTimeUnixNano': '2000000000',
                            'endTimeUnixNano': '2100000000'}}]}


def test_valid_window():
    validate_window(observation())


@pytest.mark.parametrize('kind', ['late_span', 'unknown_trace', 'duplicate', 'naive', 'late_request'])
def test_temporal_invalidity_rejected(kind):
    obs = observation()
    if kind == 'late_span':
        obs['spans'][0]['span']['endTimeUnixNano'] = '4000000000'
    elif kind == 'unknown_trace':
        obs['spans'][0]['span']['traceId'] = 'other'
    elif kind == 'duplicate':
        obs['requests'].append(obs['requests'][0])
    elif kind == 'naive':
        obs['window']['start'] = '1970-01-01T00:00:01'
    else:
        obs['requests'][0]['at'] = '1970-01-01T00:00:04+00:00'
    with pytest.raises(ValueError):
        validate_window(obs)
