"""Offline all-case visible-only reachability and initial-size audit."""
import argparse
import hashlib
import json
from pathlib import Path
from aria.investigation.change_index import ChangeIndexEvidence
from aria.investigation.external_pilot import SYSTEM


def main():
    p=argparse.ArgumentParser();p.add_argument('--artifact',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    results=[]
    for i in range(1,37):
        case=f'case-{i:03d}'
        try:
            s=ChangeIndexEvidence(a.artifact,case,max_calls=1000,max_bytes=4000000)
        except ValueError as error:
            results.append({'case':case,'status':'contract_error','error':str(error)})
            continue
        ask=lambda action:json.loads(s.request(action))
        catalog=ask({'operation':'catalog'});alert=ask({'operation':'read','file':'alert.json','length':2048})
        page=ask({'operation':'deployment_index'});first=page
        entries=[]
        while True:
            assert page['ok']; entries+=page['entries']
            if not page['truncated']:break
            page=ask({'operation':'deployment_index','offset':page['next_offset']})
        changes=0
        for sha in sorted({r['commit_sha'] for r in entries if r['commit_available']}):
            chunks=[];offset=0
            while True:
                part=ask({'operation':'inspect_change','sha':sha,'offset':offset,'length':1024})
                assert part['ok'] and not part['missing'];chunks.append(part['text'])
                if not part['truncated']:break
                offset=part['next_offset']
            text=''.join(chunks)
            assert hashlib.sha256(text.encode()).hexdigest()==part['record_sha256']
            assert json.loads(text)['sha']==sha;changes+=1
        messages=[{'role':'system','content':SYSTEM},{'role':'user','content':json.dumps({'catalog':catalog,'alert':alert,'deployment_index':first},sort_keys=True)}]
        results.append({'case':case,'status':'completed','deployments':len(entries),'available_deployed_commits':changes,
                        'initial_message_bytes':len(json.dumps(messages,ensure_ascii=True).encode()),
                        'initial_index_truncated':first['truncated'],'audit_calls':s.calls,
                        'initial_budget_note':'existing system text only; future tool instructions add bytes'})
    (a.output/'coverage.json').write_text(json.dumps(results,indent=2)+'\n')
    (a.output/'source.py').write_bytes(Path(__file__).read_bytes())
    import aria.investigation.change_index as mod
    (a.output/'change_index.py').write_bytes(Path(mod.__file__).read_bytes())
    passed=[r for r in results if r['status']=='completed']
    summary={'cases':len(results),'supported_cases':len(passed),'contract_errors':len(results)-len(passed),'deployments':sum(r['deployments'] for r in passed),'case_commit_pairs':sum(r['available_deployed_commits'] for r in passed),
             'initial_bytes_max':max(r['initial_message_bytes'] for r in passed),'initial_bytes_min':min(r['initial_message_bytes'] for r in passed),'model_calls':0}
    (a.output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in a.output.iterdir() if p.is_file()}
    (a.output/'status.json').write_text(json.dumps({'status':'completed','artifact_hashes':hashes,'model_calls':0},indent=2)+'\n')
    print(json.dumps(summary))


if __name__=='__main__':main()
