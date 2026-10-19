"""Audit selected visible trace files, preserving originals and model results."""
from collections import Counter
import hashlib
import json
from pathlib import Path
from aria.investigation.external_evidence import ExternalEvidence
from aria.investigation.trace_integrity import audit_trace_links


def main():
    root=Path(__file__).resolve().parents[1]
    data=root/'experiments/external/rootcausebench-native-baselines-v1'
    out=root/'experiments/runs/cycle4-iteration13-trace-audit-v1'
    reports=[]
    for case in ('case-001','case-002'):
        session=ExternalEvidence(data,case)
        chunks=[]; offset=0
        while True:
            answer=json.loads(session.request(dict(operation='read',file='traces.json',offset=offset,length=4096)))
            if not answer['ok']: raise ValueError(answer)
            chunks.append(answer['text'])
            if not answer['truncated']: break
            offset=answer['next_offset']
        text=''.join(chunks)
        report=audit_trace_links(json.loads(text))
        reports.append(dict(case=case,source_sha256=hashlib.sha256(text.encode()).hexdigest(),
            counts=dict(Counter(r['status'] for r in report['records'])),audit=report))
    out.mkdir(exist_ok=False)
    (out/'audit.json').write_text(json.dumps(reports,indent=2)+'\n')
    for source in (Path(__file__),root/'aria/investigation/trace_integrity.py'):
        (out/source.name).write_bytes(source.read_bytes())
    print(json.dumps([{k:v for k,v in r.items() if k!='audit'} for r in reports],indent=2))


if __name__=='__main__': main()
