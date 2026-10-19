"""Verify control artifacts, dynamic decoder and budgets; render all arms."""
import argparse
import hashlib
import json
from pathlib import Path
from jsonschema import validate
from aria.investigation.external_pilot import schema_for_evidence, indexed_schema, SYSTEM, INDEX_TOOLS


def main():
    p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args()
    r=args.run;read=lambda name:json.loads((r/name).read_text())
    for name,digest in read('status.json')['artifact_hashes'].items():assert hashlib.sha256((r/name).read_bytes()).hexdigest()==digest
    assert hashlib.sha256((r/'predictions.json').read_bytes()).hexdigest()==read('prediction-freeze.json')['sha256']
    spec=read('spec.json');assert hashlib.sha256((r/'synthetic/input-freeze.json').read_bytes()).hexdigest()==spec['manifest_sha256']
    for row in read('synthetic/input-freeze.json')['files']:assert hashlib.sha256((r/'synthetic'/row['path']).read_bytes()).hexdigest()==row['sha256']
    # Ensure the schema reconstruction uses the exact source snapshotted for this run.
    assert hashlib.sha256((Path(__file__).resolve().parents[1]/'aria/investigation/external_pilot.py').read_bytes()).hexdigest()==spec['source_hashes']['external_pilot.py']
    calls=read('calls.json');predictions=read('predictions.json');scores=read('scores.json');assert len(calls)<=24
    assert [{k:x[k] for k in ('case','arm')} for x in predictions]==spec['jobs']
    checks=[]
    for job in spec['jobs']:
        selected=[c for c in calls if all(c[k]==v for k,v in job.items())];assert len(selected)<=6
        for step,c in enumerate(selected):
            request=c['request'];assert hashlib.sha256(json.dumps(request,sort_keys=True).encode()).hexdigest()==c['request_sha256']
            assert request['model']==spec['model'] and request['options']==spec['options']
            ms=request['messages'];assert ms[0]['content']==SYSTEM+INDEX_TOOLS
            assert len(json.dumps(ms,ensure_ascii=True).encode())<=12000
            ev=[]
            for message in ms:
                if message['role']=='user':
                    content=json.loads(message['content'])
                    for key in ('evidence','deployment_index'):
                        if key in content and 'id' in content[key]:ev.append(content[key])
                    ev.extend(e for e in content.get('supplied_evidence',[]) if 'id' in e)
            schema=indexed_schema(schema_for_evidence(ev,final_only=step==5,contract='v3'),final_only=step==5)
            assert request['format']==schema
            if 'raw' in c and not c.get('timing',{}).get('late'):
                validate(json.loads(c['raw']['message']['content']),schema)
            if 'timing' in c and not c['timing']['late']:
                assert max(c['timing']['wall_seconds'],c['timing']['monotonic_seconds'])<=60
                assert max(c['timing']['batch_wall_seconds'],c['timing']['batch_monotonic_seconds'])<=720
        checks.append({**job,'calls':len(selected),'errors':sum('error' in c for c in selected),'late':sum(c.get('timing',{}).get('late',False) for c in selected)})
    lines=['# Synthetic evidence delivery mechanism control','','Two authored cases, four jobs; not four independent incidents or external accuracy.','',
           '| Case | Arm | Status | Calls | Attribution correct | Service correct | False code blame | Full logs and commits |',
           '|---|---|---|---:|---|---|---|---|']
    for score,check,prediction in zip(scores,checks,predictions):
        assert (score['case'],score['arm'])==(check['case'],check['arm'])==(prediction['case'],prediction['arm'])
        truth=read(f"synthetic/evaluator/{score['case']}/truth.json");answer=prediction.get('diagnosis') or {}
        assert score['attribution_correct']==(bool(answer) and all(answer.get(k)==truth[k] for k in ('cause_kind','root_cause_commit')))
        values=[score[k] if answer else 'not evaluated' for k in ('attribution_correct','service_correct','false_code_blame')]
        lines.append(f"| {score['case']} | {score['arm']} | {score['status']} | {check['calls']} | {values[0]} | {values[1]} | {values[2]} | {score['full_logs_and_commits_delivered']} |")
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/'README.md').write_text('\n'.join(lines)+'\n');(args.output/'checks.json').write_text(json.dumps(checks,indent=2)+'\n');(args.output/'source.py').write_bytes(Path(__file__).read_bytes())
    print('\n'.join(lines))


if __name__=='__main__':main()
