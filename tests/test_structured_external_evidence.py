import hashlib
import json
import pytest
from aria.investigation.external_evidence import CORE
from aria.investigation.structured_external_evidence import StructuredExternalEvidence


def artifact(tmp_path, source=None):
    rows = []
    for name in CORE:
        path = tmp_path / 'visible/case-001' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        text = source if name == 'context/commits.json' and source is not None else '[]'
        path.write_text(text)
        rows.append(dict(path=str(path.relative_to(tmp_path)), sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    manifest = tmp_path / 'input-freeze.json'
    manifest.write_text(json.dumps(dict(files=rows)))
    (tmp_path/'status.json').write_text(json.dumps(dict(status='completed',artifact_hashes={
        'input-freeze.json':hashlib.sha256(manifest.read_bytes()).hexdigest()})))
    return tmp_path


def test_shared_budget_and_spans(tmp_path):
    source = json.dumps([dict(sha='a'*40, diff='+é')], ensure_ascii=False)
    s = StructuredExternalEvidence(artifact(tmp_path,source),'case-001',max_calls=3)
    json.loads(s.request(dict(operation='catalog')))
    page = json.loads(s.request(dict(operation='commit_page')))
    record = json.loads(s.request(dict(operation='commit_record',sha=page['records'][0]['sha'])))
    assert record['text'] == source[record['start']:record['end']]
    assert s.calls == 3 and s.bytes_returned == sum(r['bytes'] for r in s.audit)
    with pytest.raises(RuntimeError): s.request(dict(operation='read',file='alert.json'))


@pytest.mark.parametrize('action', [dict(operation='commit_record',sha='a'*7),
    dict(operation='commit_page',file='../evaluator/ground_truth.json'),
    dict(operation='commit_page',offset=True),dict(operation='commit_page',limit=11),
    dict(operation='commit_record'),dict(operation='commit_page',source='oracle')])
def test_invalid_counted(tmp_path,action):
    s = StructuredExternalEvidence(artifact(tmp_path),'case-001')
    assert not json.loads(s.request(action))['ok']
    assert s.calls == 1 and s.bytes_returned > 0


def test_byte_exhaustion_shared(tmp_path):
    s = StructuredExternalEvidence(artifact(tmp_path),'case-001',max_bytes=1)
    with pytest.raises(RuntimeError): s.request(dict(operation='commit_page'))
    assert s.calls == 1 and s.bytes_returned == 0 and s.audit[-1]['bytes'] == 0


def test_bad_source_raw_fallback(tmp_path):
    s = StructuredExternalEvidence(artifact(tmp_path,'not json'),'case-001')
    assert not json.loads(s.request(dict(operation='commit_page')))['ok']
    assert json.loads(s.request(dict(operation='read',file='context/commits.json')))['text']=='not json'


def test_snapshot_and_unexpected_fields(tmp_path):
    root=artifact(tmp_path,json.dumps([dict(sha='a'*40, ground_truth='hidden')]))
    s=StructuredExternalEvidence(root,'case-001')
    (root/'visible/case-001/context/commits.json').write_text('[]')
    assert not json.loads(s.request(dict(operation='commit_page')))['ok']
    with pytest.raises(ValueError): StructuredExternalEvidence(root,'case-001')
