"""Descriptive tables from frozen matched predictions; no pooled legacy/retry data."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ['cycle4-iteration23-matched-v1', 'cycle4-iteration24-matched-v1']
OUT = ROOT/'experiments/runs/cycle4-iteration25-synthesis-v1'


def aggregate(rows):
    lookup = {(r['arm'],r['case']):r for r in rows}
    if len(lookup) != len(rows):
        raise ValueError('Duplicate arm/case observations')
    case_sets = {arm:{r['case'] for r in rows if r['arm']==arm} for arm in ('ordinary','checklist')}
    if not case_sets['ordinary'] or case_sets['ordinary'] != case_sets['checklist']:
        raise ValueError('Incomplete pairs')
    arms = {}
    for arm in case_sets:
        group = [r for r in rows if r['arm']==arm]
        arms[arm] = dict(incidents=len(group), exact_commit=sum(r['exact_commit'] for r in group),
            service_correct=sum(r['service_correct'] for r in group),
            abstentions=sum(r['cause_kind']=='unknown' for r in group),
            incomplete=sum(r['status']!='final_report' for r in group),
            wrong_code_attributions=sum(r['cause_kind']=='code' and not r['exact_commit'] for r in group),
            context_finalized=sum(not r['final_tools_available'] for r in group),
            requests=sum(r['attempts'] for r in group),
            estimated_micro_usd=sum(r['estimated_micro_usd'] for r in group))
    pairs = {'both_correct':0,'ordinary_only':0,'checklist_only':0,'neither_correct':0}
    for case in sorted(case_sets['ordinary']):
        a,b = (lookup[arm,case]['exact_commit'] for arm in ('ordinary','checklist'))
        key = 'both_correct' if a and b else 'ordinary_only' if a else 'checklist_only' if b else 'neither_correct'
        pairs[key] += 1
    return dict(arms=arms,paired_exact_commit=pairs,
        inference='Descriptive, developer-exposed five-case selection; no significance, equivalence or population claim',
        evidence_support='Requires separate manual review; native correctness is not explanation faithfulness')


def main():
    manifest = []
    def read(path):
        wire=path.read_bytes()
        manifest.append(dict(path=str(path.relative_to(ROOT)),sha256=hashlib.sha256(wire).hexdigest()))
        return wire
    rows=[]; reference=None
    for name in SOURCES:
        folder=ROOT/'experiments/runs'/name
        spec=json.loads(read(folder/'spec.json'))
        contract={k:spec[k] for k in ('prompts','schema','tool','recover_excess_tools','case_cap_micro_usd','remaining_floor_micro_usd')}
        if reference is not None and contract != reference:
            raise ValueError('Non-comparable contracts')
        reference=contract
        for arm in ('ordinary','checklist'):
            part=folder/arm
            wire=read(part/'predictions.json')
            freeze=json.loads(read(part/'prediction-freeze.json'))
            if hashlib.sha256(wire).hexdigest()!=freeze['sha256']:
                raise ValueError('Prediction freeze changed')
            predictions=json.loads(wire)
            scores={r['case']:r for r in json.loads(read(part/'scores.json'))}
            audits={r['case']:r for r in json.loads(read(part/'delivery-audit-v2.json'))}
            if [p['case'] for p in predictions]!=spec['cases'] or set(scores)!=set(spec['cases']) or set(audits)!=set(spec['cases']):
                raise ValueError('Incomplete frozen batch')
            for p in predictions:
                case=p['case']; s=scores[case]; a=audits[case]
                trajectory=[json.loads(line) for line in read(part/case/'trajectory.jsonl').decode().splitlines()]
                paid=[r for r in trajectory if 'request_id' in r]
                if len(paid)!=p['attempts'] or sum(r.get('estimated_micro_usd',0) for r in paid)!=a['estimated_micro_usd']:
                    raise ValueError('Trajectory accounting differs')
                rows.append(dict(batch=name,arm=arm,case=case,status=p['status'],
                    cause_kind=(p.get('answer') or {}).get('cause_kind'),
                    **{k:s[k] for k in ('exact_commit','service_correct','remediation_match','blast_radius_jaccard')},
                    **{k:a[k] for k in ('attempts','estimated_micro_usd','api_seconds','final_tools_available')},
                    rejected_batches=sum('rejected_tool_batch' in r for r in trajectory)))
    result=aggregate(rows)
    OUT.mkdir(exist_ok=False)
    (OUT/'summary.json').write_text(json.dumps(dict(**result,rows=rows,input_manifest=manifest),indent=2)+'\n')
    lines=['# Matched external development results','',result['inference'], '',
           '| Case | Arm | Exact commit | Service | Cause verdict | Requests | Estimated USD | Context-finalized |',
           '|---|---|---:|---:|---|---:|---:|---|']
    for r in sorted(rows,key=lambda x:(x['case'],x['arm'])):
        lines.append(f"|{r['case']}|{r['arm']}|{int(r['exact_commit'])}|{int(r['service_correct'])}|{r['cause_kind']}|{r['attempts']}|{r['estimated_micro_usd']/1e6:.6f}|{not r['final_tools_available']}|")
    lines += ['', 'Correctness is native-label agreement, not executed causal validation or verified repair.',
              'Unknown counts as non-correct for exact attribution and separately as abstention.',
              'Cases—not requests, spans or repeated arms—are the comparison units.',
              'Explanation defects and benchmark limitations are documented in iteration23/24 reports.']
    (OUT/'table.md').write_text('\n'.join(lines)+'\n')
    (OUT/'summary-source.py').write_bytes(Path(__file__).read_bytes())
    print(json.dumps(result,indent=2))


if __name__ == '__main__': main()
