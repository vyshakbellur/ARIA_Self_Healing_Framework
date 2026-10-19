"""Descriptive census of six frozen development trajectories; no inference."""
import hashlib
import json
from pathlib import Path


def main():
    root=Path(__file__).resolve().parents[1]
    runs=root/'experiments/runs'; out=runs/'cycle4-iteration19-crosscase-v1'
    rows=[]
    for iteration,case,suffix in ((3,'code','structured'),(10,'data','data'),(18,'configuration','config')):
        for arm in ('ordinary','checklist'):
            folder=runs/f'cycle4-iteration{iteration}-{arm}-{suffix}-v1'
            result=json.loads((folder/'result.json').read_text())
            trajectory=[json.loads(x) for x in (folder/'trajectory.jsonl').read_text().splitlines()]
            calls=[r for r in trajectory if 'request_id' in r]
            toolrows=[r for r in trajectory if 'tool_call' in r]
            last=calls[-1]['payload']
            rows.append(dict(case=case,arm=arm,artifact=str(folder.relative_to(root)),
                hashes={name:hashlib.sha256((folder/name).read_bytes()).hexdigest() for name in ('result.json','trajectory.jsonl','library.json','runner.py')},
                status=result['status'],model=calls[0]['payload']['model'],reasoning=calls[0]['payload'].get('reasoning'),
                api_requests=len(calls),tool_calls=len(toolrows),trace_queries=sum(r['tool_call']['name']=='trace_identity' for r in toolrows),
                final_tools_available='tools' in last,final_payload_bytes=len(json.dumps(last,ensure_ascii=True).encode()),
                turns_remaining_to_cap=10-len(calls),
                tool_output_serialized_bytes=sum(len(json.dumps(r['tool_result'],ensure_ascii=True).encode()) for r in toolrows),
                estimated_micro_usd=sum(r.get('estimated_micro_usd',0) for r in calls),
                api_seconds=round(sum(r['elapsed_seconds'] for r in calls),3)))
    pairs_equal=all(rows[i]['hashes']['library.json']==rows[i+1]['hashes']['library.json'] for i in (0,2,4))
    report=dict(rows=rows,equal_libraries_within_pairs=pairs_equal,
        limitations=['Three authored development mechanisms on one application; not six independent incidents.',
                     'Different evidence libraries and output contracts across cases; do not pool as controlled efficacy.',
                     'Tool-disabled final does not show that additional context would improve accuracy or verification.',
                     'No extra API calls and no retrospective alteration of predictions.'])
    out.mkdir(exist_ok=False)
    (out/'audit.json').write_text(json.dumps(report,indent=2)+'\n')
    (out/'audit-source.py').write_bytes(Path(__file__).read_bytes())
    print(json.dumps({**report,'rows':[{k:v for k,v in r.items() if k!='hashes'} for r in rows]},indent=2))


if __name__=='__main__': main()
