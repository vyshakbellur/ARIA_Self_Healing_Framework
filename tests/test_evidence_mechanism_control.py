import json
from jsonschema import validate
from aria.investigation.change_index import ChangeIndexEvidence
from aria.investigation.external_pilot import investigate_external
from scripts.run_evidence_mechanism_control import fixture, PACKET, A, B
from tests.test_external_pilot import answer


def test_fixture_complete_and_labels_not_visible(tmp_path):
    root=tmp_path/'fixture';fixture(root)
    for case in ('case-001','case-002'):
        s=ChangeIndexEvidence(root,case)
        for name in PACKET:
            result=json.loads(s.request({'operation':'read','file':name,'length':2048}))
            assert result['ok'] and not result['truncated']
            assert 'root_cause_commit' not in result['text'] and 'cause_kind' not in result['text']
        commits=json.loads((root/'visible'/case/'context/commits.json').read_text())
        assert [r['sha'] for r in commits]==[B,A]
        assert not json.loads(s.request({'operation':'read','file':'../../evaluator/'+case+'/truth.json'}))['ok']


def test_packet_delivery_matches_full_visible_files(tmp_path):
    root=tmp_path/'fixture';fixture(root);packets=[]
    def complete(messages,schema):
        packet=json.loads(messages[1]['content']);packets.append(packet)
        a=answer('unknown',None);a['evidence_ids']=['E3','E4'];result={'diagnosis':a};validate(result,schema)
        return result
    result=investigate_external(ChangeIndexEvidence(root,'case-001'),complete,indexed=True,contract='v3',packet_files=PACKET)
    assert result['status']=='completed'
    assert [e['id'] for e in packets[0]['supplied_evidence']]==['E3','E4']
    for e,name in zip(packets[0]['supplied_evidence'],PACKET):
        assert e['result']['text']==(root/'visible/case-001'/name).read_text()
    assert len(result['actions'])==4


def test_default_has_no_supplied_packet(tmp_path):
    root=tmp_path/'fixture';fixture(root)
    def complete(messages,schema):
        assert 'supplied_evidence' not in json.loads(messages[1]['content'])
        a=answer('unknown',None);a['evidence_ids']=['E1'];return {'diagnosis':a}
    result=investigate_external(ChangeIndexEvidence(root,'case-002'),complete,indexed=True,contract='v3')
    assert result['status']=='completed' and len(result['actions'])==2
