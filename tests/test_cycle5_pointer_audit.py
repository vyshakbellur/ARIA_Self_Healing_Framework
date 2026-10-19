import json
from scripts.audit_cycle5_baselines import pointer_audit,interval_audit
import pytest


def test_only_delivered_pointers_count(tmp_path):
    (tmp_path/'result.json').write_text(json.dumps({'answer':{'evidence':['/spans/2 /runtime/0 /spans/99']}}))
    rows=[{'request_intent':{'source_pointer':'/spans/99'}},
          {'tool_call':{},'tool_result':{'records':[{'source_pointer':'/spans/2',
            'runtime_candidates':[{'source_pointer':'/runtime/0'}]}]}},
          {'tool_call':{},'tool_result':{'error':'not delivered'}}]
    (tmp_path/'trajectory.jsonl').write_text('\n'.join(json.dumps(r) for r in rows))
    result=pointer_audit(tmp_path)
    assert result['not_delivered_by_trace_tool']==['/spans/99']
    assert len(result['cited'])==3


def test_interval_audit_uses_identity_not_array_order():
    def row(sid,parent,start,end,service):
        return {'resource':{'service.name':service},'span':dict(traceId='t',spanId=sid,parentSpanId=parent,
                startTimeUnixNano=str(start),endTimeUnixNano=str(end))}
    obs={'spans':[row('c','p',10,21,'child'),row('p','',5,20,'parent')]}
    value=interval_audit(obs)
    assert value['edges']==1 and value['cross_service_violations']==1
    assert value['max_excursion_ns']==1
    obs['spans'].append(obs['spans'][0])
    with pytest.raises(ValueError):interval_audit(obs)
