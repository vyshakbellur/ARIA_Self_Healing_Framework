"""Authored paired mechanism controls; not external benchmark efficacy."""
import argparse
import copy
import hashlib
import json
import time
from pathlib import Path
from urllib.request import Request, urlopen
from aria.investigation.external_evidence import CORE
from aria.investigation.change_index import ChangeIndexEvidence
from aria.investigation.external_pilot import investigate_external
from aria.investigation.deadline import DeadlineGate, guarded_fetch
from scripts.check_live_action_interface import save, sha, inventory
from scripts.run_external_pilot import MODEL, OPTIONS

PACKET = ('logs.ndjson', 'context/commits.json')
A = hashlib.sha1(b'coordinate-validator-change').hexdigest()
B = hashlib.sha1(b'log-format-change').hexdigest()


def fixture(root):
    root.mkdir(); manifest=[]
    for number in (1, 2):
        case=f'case-{number:03d}'
        diff=('- if abs(lat) > 90: reject()\n+ if abs(lat) > 45: reject()' if number==1 else
              '- if abs(lat) > 90: reject()\n+ limit = 90\n+ if abs(lat) > limit: reject()')
        value=60 if number==1 else 412.7
        files={name:[] for name in CORE}
        files.update({
            'alert.json': {'service':'geo-worker','fired_at':'2026-01-01T10:05:00Z','summary':'coordinate rejection ratio increased; queue age rising'},
            'logs.ndjson': [
                {'timestamp':'2026-01-01T09:59:00Z','service':'geo-worker','latitude':60,'result':'accepted'},
                {'timestamp':'2026-01-01T10:02:00Z','service':'geo-worker','source':'external-feed','latitude':value,'result':'rejected','error':'latitude out of range','offset':217},
                {'timestamp':'2026-01-01T10:03:00Z','service':'geo-worker','source':'external-feed','latitude':value,'result':'rejected','error':'latitude out of range','offset':217}],
            'context/commits.json': [
                {'sha':B,'service':'geo-worker','diff':'- log("processed", count)\n+ log("processed count=%d", count)'},
                {'sha':A,'service':'geo-worker','file':'validate.py','specification':'Valid latitude is between -90 and 90 inclusive.','diff':diff}],
            'context/deploys.json': [
                {'service':'geo-worker','timestamp':'2026-01-01T09:58:00Z','commit_sha':B},
                {'service':'geo-worker','timestamp':'2026-01-01T10:00:00Z','commit_sha':A}]})
        for name in sorted(CORE):
            p=root/'visible'/case/name;p.parent.mkdir(parents=True,exist_ok=True)
            if name=='logs.ndjson': p.write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in files[name]))
            else: save(p,files[name])
            if name in PACKET: assert len(p.read_text())<=2048
            manifest.append({'path':str(p.relative_to(root)),'sha256':sha(p)})
        p=root/'evaluator'/case/'truth.json';p.parent.mkdir(parents=True,exist_ok=True)
        save(p,{'cause_kind':'code' if number==1 else 'no_code','root_cause_commit':A if number==1 else None,'first_failing_service':'geo-worker'})
        manifest.append({'path':str(p.relative_to(root)),'sha256':sha(p)})
    save(root/'input-freeze.json',{'files':manifest})
    save(root/'status.json',{'status':'completed','artifact_hashes':{'input-freeze.json':sha(root/'input-freeze.json')}})


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);args=p.parse_args();out=args.output
    out.mkdir(parents=True,exist_ok=False);save(out/'status.json',{'status':'running'})
    fixture(out/'synthetic');before=inventory();save(out/'model-before.json',before)
    digest=next(x['digest'] for x in before['models'] if x['name']==MODEL)
    jobs=[{'case':case,'arm':arm} for case,arms in [('case-001',('retrieval','packet')),('case-002',('packet','retrieval'))] for arm in arms]
    root=Path(__file__).resolve().parents[1]
    sources=[Path(__file__)]+[root/'aria/investigation'/name for name in ('external_pilot.py','change_index.py','external_evidence.py','deadline.py')]
    for source in sources:(out/source.name).write_bytes(source.read_bytes())
    save(out/'spec.json',{'jobs':jobs,'model':MODEL,'digest':digest,'options':OPTIONS,'packet_files':PACKET,'contract':'v3','max_calls':24,'max_calls_per_job':6,'max_message_bytes':12000,'call_seconds':60,'batch_seconds':720,'manifest_sha256':sha(out/'synthetic/input-freeze.json'),'source_hashes':{s.name:sha(s) for s in sources}})
    gate=DeadlineGate(batch_seconds=720,call_seconds=60);calls=[];predictions=[];halted=False
    for job in jobs:
        def complete(messages,schema):
            nonlocal halted
            if halted or len(calls)>=24:raise RuntimeError('batch closed')
            try:stamp=gate.begin()
            except Exception:halted=True;raise
            body=copy.deepcopy({'model':MODEL,'messages':messages,'format':schema,'stream':False,'options':OPTIONS,'keep_alive':0})
            wire=json.dumps(body,sort_keys=True).encode();record={**job,'request':body,'request_sha256':hashlib.sha256(wire).hexdigest(),'clock_stamp':stamp};calls.append(record);save(out/'calls.json',calls)
            try:
                def fetch(timeout):
                    with urlopen(Request('http://localhost:11434/api/chat',data=wire,headers={'Content-Type':'application/json'}),timeout=timeout) as response:return json.loads(response.read())
                raw=guarded_fetch(gate,stamp,fetch,record)
            except Exception as error:halted=True;record['error']=f'{type(error).__name__}: {error}';raise
            finally:record['finished']=time.time();save(out/'calls.json',calls)
            if raw.get('model')!=MODEL or not raw.get('done') or raw.get('done_reason')!='stop':raise ValueError('incomplete generation/model mismatch')
            if type(raw.get('prompt_eval_count')) is not int or raw['prompt_eval_count']+OPTIONS['num_predict']>OPTIONS['num_ctx']:raise ValueError('context budget')
            return json.loads(raw['message']['content'])
        result={'status':'not_run_batch_halted','diagnosis':None} if halted else investigate_external(ChangeIndexEvidence(out/'synthetic',job['case']),complete,indexed=True,contract='v3',packet_files=PACKET if job['arm']=='packet' else ())
        predictions.append({**job,**result});save(out/'predictions.json',predictions);print(job,result['status'],len(calls),flush=True)
    save(out/'prediction-freeze.json',{'sha256':sha(out/'predictions.json'),'oracle_contents_opened':False})
    # Labels are developer-authored, but case truth files enter evaluation only here.
    hashes={r['path']:r['sha256'] for r in json.loads((out/'synthetic/input-freeze.json').read_text())['files']}
    scores=[]
    for row in predictions:
        relative=f"evaluator/{row['case']}/truth.json";assert sha(out/'synthetic'/relative)==hashes[relative]
        truth=json.loads((out/'synthetic'/relative).read_text());answer=row.get('diagnosis') or {}
        fully_read={e['result'].get('file') for e in row.get('delivered',[]) if e['result'].get('ok') and e['result'].get('text') and e['result'].get('offset')==0 and not e['result'].get('truncated') and e['result'].get('file') in PACKET and e['result']['text']==(out/'synthetic/visible'/row['case']/e['result']['file']).read_text()}
        scores.append({**{k:row[k] for k in ('case','arm','status')},'attribution_correct':bool(answer) and all(answer.get(k)==truth[k] for k in ('cause_kind','root_cause_commit')),'service_correct':answer.get('first_failing_service')==truth['first_failing_service'],'false_code_blame':truth['cause_kind']=='no_code' and answer.get('cause_kind')=='code','full_logs_and_commits_delivered':set(PACKET)<=fully_read,'explanation_support':'manual_review_required','remedy_safety':'not_evaluated'})
    save(out/'scores.json',scores);assert sha(out/'predictions.json')==json.loads((out/'prediction-freeze.json').read_text())['sha256']
    after=inventory();save(out/'model-after.json',after);unchanged=next(x['digest'] for x in after['models'] if x['name']==MODEL)==digest
    save(out/'status.json',{'status':'completed' if unchanged and not halted else 'incomplete','calls':len(calls),'model_digest_unchanged':unchanged,'artifact_hashes':{p.name:sha(p) for p in out.iterdir() if p.is_file() and p.name!='status.json'}})
    print(json.dumps(scores),flush=True)


if __name__=='__main__':main()
