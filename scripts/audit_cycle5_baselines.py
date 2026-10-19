"""Audit delivered citation locations; no automatic semantic-support claim."""
import json
from pathlib import Path
import re
from scripts.audit_cycle3_pilots import audit

ROOT = Path(__file__).resolve().parents[1]


def interval_audit(observation):
    records=observation['spans']
    index={(r['span']['traceId'],r['span']['spanId']):r for r in records}
    if len(index)!=len(records):raise ValueError('Duplicate span identity')
    edges=[]
    for i,row in enumerate(records):
        span=row['span']
        parent=index.get((span['traceId'],span.get('parentSpanId')))
        if parent is None:continue
        p=parent['span']
        excursion=max(int(p['startTimeUnixNano'])-int(span['startTimeUnixNano']),
                      int(span['endTimeUnixNano'])-int(p['endTimeUnixNano']),0)
        edges.append(dict(child_pointer=f'/spans/{i}',parent_span_id=p['spanId'],
            cross_service=parent['resource'].get('service.name')!=row['resource'].get('service.name'),
            excursion_ns=excursion))
    return dict(edges=len(edges),outside_parent=sum(e['excursion_ns']>0 for e in edges),
        cross_service_edges=sum(e['cross_service'] for e in edges),
        cross_service_violations=sum(e['cross_service'] and e['excursion_ns']>0 for e in edges),
        max_excursion_ns=max((e['excursion_ns'] for e in edges),default=0),details=edges,
        limitation='Containment diagnostic only; asynchronous spans need not nest. Cause not established; do not repair timestamps.')


def pointer_audit(folder):
    rows = [json.loads(line) for line in (folder/'trajectory.jsonl').read_text().splitlines()]
    result = json.loads((folder/'result.json').read_text())
    delivered = set()
    def walk(value):
        if isinstance(value, dict):
            if isinstance(value.get('source_pointer'), str):
                delivered.add(value['source_pointer'])
            for child in value.values():walk(child)
        elif isinstance(value, list):
            for child in value:walk(child)
    for row in rows:
        if 'tool_call' in row:walk(row.get('tool_result'))
    cited = set(re.findall(r'/(?:spans|runtime)/[0-9]+', json.dumps(result.get('answer',{}))))
    return dict(cited=sorted(cited), delivered=sorted(delivered),
        not_delivered_by_trace_tool=sorted(cited-delivered),
        limitation='Pointer receipt is not semantic support; raw-document citations require separate line review.')


def main():
    base=ROOT/'experiments/runs/cycle5-iteration12-ordinary-v1'
    out=ROOT/'experiments/runs/cycle5-iteration13-support-audit-v2'
    result={case:dict(lines=audit(base/case),pointers=pointer_audit(base/case))
            for case in ('case-01','case-02')}
    for case in result:
        obs=json.loads((ROOT/'experiments/runs/cycle5-iteration11-bundles-v1'/case/'observation.json').read_text())
        result[case]['intervals']=interval_audit(obs)
    out.mkdir(exist_ok=False)
    (out/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    (out/'source.py').write_bytes(Path(__file__).read_bytes())
    for case,row in result.items():
        print(json.dumps(dict(case=case,line_citations=len(row['lines']['citations']),
            line_citations_not_delivered=row['lines']['citations_with_unretrieved_lines'],
            pointers=row['pointers'])))


if __name__=='__main__':main()
