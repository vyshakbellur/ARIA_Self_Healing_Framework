import json
import pytest
from aria.investigation.change_index import ChangeIndexEvidence
from tests.test_deployment_evidence import session
from scripts.check_live_action_interface import save, sha


def build(tmp_path, **kwargs):
    root=tmp_path / "data"; session(root)
    path=root/'visible/case-001/context/deploys.json'
    rows=json.loads(path.read_text())
    for row in rows: row['timestamp']='2026-01-01T00:00:00Z'
    save(path,rows)
    manifest=json.loads((root/'input-freeze.json').read_text())
    for row in manifest['files']: row['sha256']=sha(root/row['path'])
    save(root/'input-freeze.json',manifest)
    save(root/'status.json',{'status':'completed','artifact_hashes':{'input-freeze.json':sha(root/'input-freeze.json')}})
    return root, ChangeIndexEvidence(root, "case-001", **kwargs)


def test_all_services_and_lookup_pagination(tmp_path):
    _, s = build(tmp_path)
    index=json.loads(s.request({"operation":"deployment_index"}))
    assert [x['service'] for x in index['entries']] == ['api','other','api']
    a=json.loads(s.request({"operation":"inspect_change","sha":"a"*40,"length":10}))
    b=json.loads(s.request({"operation":"inspect_change","sha":"a"*40,"offset":a['next_offset']}))
    assert json.loads(a['text']+b['text']) == {'sha':'a'*40,'diff':'innocent'}
    assert a['record_sha256']==b['record_sha256']
    assert s.bytes_returned==sum(r['bytes'] for r in s.audit)


def test_index_pagination_and_missing(tmp_path):
    _,s=build(tmp_path)
    a=json.loads(s.request({'operation':'deployment_index','limit':1}))
    b=json.loads(s.request({'operation':'deployment_index','offset':a['next_offset'],'limit':2}))
    assert a['truncated'] and not b['truncated']
    r=json.loads(s.request({'operation':'inspect_change','sha':'c'*40}))
    assert r['missing'] and r['text']==''


@pytest.mark.parametrize('action',[{'operation':'inspect_change','sha':'../truth'}, {'operation':'deployment_index','limit':99}, {'operation':'inspect_change','sha':'a'*40,'file':'../truth'}, {'operation':'deployment_index','offset':True}])
def test_invalid_actions(tmp_path,action):
    _,s=build(tmp_path)
    assert not json.loads(s.request(action))['ok']


def test_caps(tmp_path):
    _,s=build(tmp_path,max_bytes=1)
    with pytest.raises(RuntimeError): s.request({'operation':'deployment_index'})
    assert s.calls==1 and s.bytes_returned==0


def test_duplicate_hash_rejected(tmp_path):
    root,_=build(tmp_path)
    p=root/'visible/case-001/context/commits.json'; values=json.loads(p.read_text());values.append(values[0]);save(p,values)
    manifest=json.loads((root/'input-freeze.json').read_text())
    for r in manifest['files']: r['sha256']=sha(root/r['path'])
    save(root/'input-freeze.json',manifest);save(root/'status.json',{'status':'completed','artifact_hashes':{'input-freeze.json':sha(root/'input-freeze.json')}})
    with pytest.raises(ValueError,match='duplicate'): ChangeIndexEvidence(root,'case-001')
