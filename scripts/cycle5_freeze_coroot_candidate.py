"""Freeze small external source candidate; no execution or diagnosis admission."""
import hashlib
import json
from pathlib import Path
import requests

PIN='585c45a7bffdcfe5398776c171aad6ddac869931'
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'experiments/external/coroot-cycle5-candidate-v1'
PREFIXES=('services/product-catalog/','services/recommendation-service/','services/api-gateway/')
EXPLICIT={'LICENSE','README.md','scenarios/database/pg-exclusive-lock.yaml',
          'operator/internal/actions/workload.go','operator/internal/dbtool/dbtool.go'}


def main():
    if OUT.exists():raise FileExistsError(OUT)
    api='https://api.github.com/repos/coroot/rca-lab'
    r=requests.get(api+'/git/trees/'+PIN,params={'recursive':1},timeout=20);r.raise_for_status()
    tree=r.json()
    if tree.get('truncated'):raise ValueError('Truncated tree')
    selected=[e for e in tree['tree'] if e['type']=='blob' and
        (e['path'] in EXPLICIT or (e['path'].startswith(PREFIXES) and '/variants/' not in e['path']))]
    if sum(e['size'] for e in selected)>5000000:raise ValueError('Source exceeds5MB cap')
    contents={};records=[]
    for entry in selected:
        name=entry['path']
        if entry['mode'] not in ('100644','100755') or '..' in Path(name).parts:raise ValueError('Unsafe source')
        r=requests.get(f'https://raw.githubusercontent.com/coroot/rca-lab/{PIN}/{name}',timeout=20);r.raise_for_status()
        raw=r.content
        gitsha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
        if len(raw)!=entry['size'] or gitsha!=entry['sha']:raise ValueError('Git blob mismatch')
        contents[name]=raw
        records.append(dict(path=name,bytes=len(raw),git_blob=gitsha,sha256=hashlib.sha256(raw).hexdigest()))
    r=requests.get(api+'/commits',params={'sha':PIN,'path':'scenarios/database/pg-exclusive-lock.yaml','per_page':5},timeout=20)
    r.raise_for_status()
    history=[dict(revision=c['sha'],subject=c['commit']['message'].splitlines()[0],
                  committed_at=c['commit']['committer']['date']) for c in r.json()]
    OUT.mkdir()
    for name,raw in contents.items():
        path=OUT/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
    manifest=dict(upstream='https://github.com/coroot/rca-lab',pin=PIN,files=records,
        selected_bytes=sum(len(v) for v in contents.values()),scenario_history=history,
        exposure='developer inspected scenario and source; not heldout',
        admitted_for_diagnosis=False,scope='source feasibility only; native cluster not run',
        evaluator_only=['README.md','scenarios/','operator/','manifest.json'])
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(dict(files=len(records),bytes=manifest['selected_bytes'],history=history)))


if __name__=='__main__':main()
