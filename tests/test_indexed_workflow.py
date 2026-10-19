import json
import copy
import pytest
from jsonschema import validate
from aria.investigation.external_pilot import investigate_external, schema_for_evidence, indexed_schema
from tests.test_change_index import build
from tests.test_external_pilot import answer


def test_index_change_answer_loop(tmp_path):
    _, session=build(tmp_path);seen=[]
    def complete(messages,schema):
        seen.append(messages)
        if len(seen)==1:
            packet=json.loads(messages[1]['content'])
            assert len(packet['deployment_index']['result']['entries'])==3
            result={'request':{'operation':'inspect_change','sha':'a'*40,'offset':0,'length':1024}}
        else:
            assert 'innocent' in messages[-1]['content']
            a=answer('code','a'*40);a['evidence_ids']=['E3','E3'];result={'diagnosis':a}
        validate(result,schema);return result
    r=investigate_external(session,complete,indexed=True,contract='v3')
    assert r['status']=='completed' and r['duplicate_citation_count']==1
    assert len(seen[0])==2 and len(seen[1])==4
    assert r['delivered'][2]['result']['kind']=='inspect_change'


def test_final_only_has_no_actions():
    s=schema_for_evidence([{'id':'E1','result':{'ok':True,'text':'alert'}}],True,'v3')
    assert indexed_schema(s,True)==s


def test_initial_index_reversal_is_presentation_only(tmp_path):
    packets=[];results=[];schemas=[]
    for reversed_page in (False, True):
        (tmp_path / str(reversed_page)).mkdir()
        _,session=build(tmp_path / str(reversed_page))
        def complete(messages,schema):
            packets.append(copy.deepcopy(messages));schemas.append(schema)
            a=answer('unknown',None);a['evidence_ids']=['E1']
            return {'diagnosis':a}
        results.append(investigate_external(session,complete,indexed=True,contract='v3',reverse_initial_index=reversed_page))
    source=json.loads(packets[0][1]['content']);reversed_packet=json.loads(packets[1][1]['content'])
    assert source['deployment_index']['result']['entries'] != reversed_packet['deployment_index']['result']['entries']
    reversed_packet['deployment_index']['result']['entries'].reverse()
    assert source==reversed_packet and schemas[0]==schemas[1]
    assert packets[0][0]==packets[1][0]
    assert results[0]['actions']==results[1]['actions']
    assert results[0]['evidence_audit']==results[1]['evidence_audit']
    assert results[1]['delivered'][1]['result']['entries']==list(reversed(results[0]['delivered'][1]['result']['entries']))


def test_reversal_requires_indexed_acquisition():
    with pytest.raises(ValueError,match='requires indexed'):
        investigate_external(None,None,reverse_initial_index=True)
