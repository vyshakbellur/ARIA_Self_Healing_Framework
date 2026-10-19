import json
import shutil
import copy
from collections import Counter
import pytest
from aria.investigation.coroot_observation import build, project, ns
from scripts.cycle5_freeze_coroot20 import CAPTURE, SOURCE


@pytest.fixture
def window():
    if not CAPTURE.exists() or not SOURCE.exists():
        pytest.skip("local-only Coroot capture/source not installed")
    phases=json.loads((CAPTURE/'phases.json').read_text())
    return phases[0]['start'],phases[1]['end']


def test_prerepair_excludes_recovery_and_control_metadata(window):
    library,obs=build(CAPTURE,SOURCE,*window)
    assert len(obs['requests'])==8
    assert sorted(r['status'] for r in obs['requests'])==[200]*4+[504]*4
    recovery=json.loads((CAPTURE/'phases.json').read_text())[2]
    text=json.dumps(library._docs)
    assert all(r['trace_id'] not in text for r in recovery['requests'])
    assert 'aria-c5-' not in text
    assert not any(k.startswith(('scenarios/','operator/')) for k in library.catalog())
    assert 'README.md' not in library.catalog()
    assert 'pg_sleep' in text  # Legitimate observed SQL, not synthetic oracle label.
    assert all('application_name' not in row for s in obs['database_snapshots'] for row in s['activity'])


def test_each_request_has_two_services_and_log(window):
    obs=project(CAPTURE,*window)
    for r in obs['requests']:
        assert {s['service'] for s in obs['spans'] if s['span']['traceId']==r['trace_id']} >= {'api-gateway','product-catalog'}
        assert any(x['log'].get('traceId')==r['trace_id'] for x in obs['logs'])


def test_metric_and_snapshot_cutoff(window):
    obs=project(CAPTURE,*window)
    low,high=map(ns,window)
    assert all(low<=ns(s['at'])<=high for s in obs['database_snapshots'])
    for row in obs['metrics']:
        for value in row['metric'].values():
            if isinstance(value,dict):
                assert all(low<=int(p['timeUnixNano'])<=high for p in value.get('dataPoints',[]))


def test_invalid_window_rejected(window):
    with pytest.raises(ValueError):project(CAPTURE,window[1],window[0])
    with pytest.raises(ValueError):ns('2026-09-30T00:00:00')


def test_mutated_source_rejected(tmp_path,window):
    source=tmp_path/'source'
    shutil.copytree(SOURCE,source)
    (source/'services/api-gateway/app.py').write_text('changed')
    with pytest.raises(ValueError,match='Source mismatch'):build(CAPTURE,source,*window)


def test_source_traversal_rejected(tmp_path,window):
    source=tmp_path/'source'
    shutil.copytree(SOURCE,source)
    manifest=json.loads((source/'manifest.json').read_text())
    manifest['files'][5]['path']='services/../../escape.py'
    (source/'manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError,match='Invalid source path'):build(CAPTURE,source,*window)


def test_compact_render_preserves_every_metric_point(window):
    library,obs=build(CAPTURE,SOURCE,*window)
    expected=[]
    for row in obs['metrics']:
        for kind,value in row['metric'].items():
            if isinstance(value,dict) and 'dataPoints' in value:
                for point in value['dataPoints']:
                    single=copy.deepcopy(row)
                    single['metric'][kind]['dataPoints']=[point]
                    expected.append(json.dumps(single,sort_keys=True))
    actual=[json.dumps(json.loads(line),sort_keys=True) for line in library._docs['observation/metrics']]
    assert Counter(actual)==Counter(expected)
    for key in ('requests','spans','logs','database_snapshots'):
        assert [json.loads(line) for line in library._docs['observation/'+key]]==obs[key]
