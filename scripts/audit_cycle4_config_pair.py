"""Frozen prediction and delivery audit; semantic explanation review remains manual."""
import hashlib
import json
from pathlib import Path
import re


def main():
    root = Path(__file__).resolve().parents[1]
    runs = root/'experiments/runs'
    out = runs/'cycle4-iteration18-config-audit-v1'; out.mkdir(exist_ok=False)
    folders = {arm:runs/f'cycle4-iteration18-{arm}-config-v1' for arm in ('ordinary','checklist')}
    frozen = {arm:{name:hashlib.sha256((folder/name).read_bytes()).hexdigest()
                   for name in ('result.json','trajectory.jsonl','library.json','runner.py')}
              for arm,folder in folders.items()}
    (out/'prediction-hashes.json').write_text(json.dumps(frozen,indent=2)+'\n')
    # Only after freezing both predictions, read the experiment's attribution oracle.
    commits=json.loads((runs/'cycle4-iteration16-config-journey-v1/config-commits.json').read_text())
    reports=[]
    for arm,folder in folders.items():
        result=json.loads((folder/'result.json').read_text()); answer=result['answer']
        library=json.loads((folder/'library.json').read_text())
        trajectory=[json.loads(x) for x in (folder/'trajectory.jsonl').read_text().splitlines()]
        calls=[r for r in trajectory if 'request_id' in r]
        delivered={}; exact=True; tools=[]
        for row in trajectory:
            if 'tool_call' not in row: continue
            tools.append(row['tool_call']['name'])
            value=row['tool_result']
            if 'document' not in value: continue
            doc=value['document']; seen=delivered.setdefault(doc,set())
            for line in value['lines']:
                exact &= library[doc][line['line']-1] == line['text']; seen.add(line['line'])
        citations=[]
        for cite in answer['evidence']:
            normalized=cite.replace('\u2013','-').replace('\u2014','-')
            matches=[]
            for doc in library:
                match=re.search(re.escape(doc)+r'(?:\s+lines\s+|:)(\d+)(?:-(\d+))?',normalized)
                if match:
                    lo=int(match[1]); hi=int(match[2] or lo)
                    matches.append(dict(document=doc,start=lo,end=hi,
                        delivered=set(range(lo,hi+1)) <= delivered.get(doc,set())))
            citations.append(dict(text=cite,primary_ranges=matches))
        checks=dict(valid_final=result['status']=='final_report',configuration=answer['cause_kind']=='configuration',
            origin=answer['origin_service']=='frontend',commit=answer['responsible_commit']==commits['candidate'],
            action=answer['action_category']=='restore_configuration',target=answer['action_target']=='frontend',
            affected_services=answer['affected_services']==['frontend'],retrieval_text_exact=bool(exact))
        reports.append(dict(arm=arm,checks=checks,primary_citation_ranges=citations,
            requests=len(calls),tool_calls=len(tools),trace_queries=tools.count('trace_identity'),
            estimated_micro_usd=sum(r.get('estimated_micro_usd',0) for r in calls),
            api_seconds=sum(r['elapsed_seconds'] for r in calls),
            final_tools_available='tools' in calls[-1]['payload'],
            final_payload_bytes=len(json.dumps(calls[-1]['payload'],ensure_ascii=True).encode())))
    result=dict(reports=reports,equal_libraries=frozen['ordinary']['library.json']==frozen['checklist']['library.json'],
        limitations=['One development case, no significance test.',
                     'Primary citation ranges checked mechanically; secondary ranges and semantic support reviewed separately.',
                     'Correct proposal is not executed model repair; API duration is not developer time saved.'])
    (out/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    (out/'audit-source.py').write_bytes(Path(__file__).read_bytes())
    print(json.dumps(result,indent=2))


if __name__=='__main__': main()
