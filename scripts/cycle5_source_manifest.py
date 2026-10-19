"""Freeze reviewed cross-service reference source; no claim of full repo export."""
import hashlib
import json
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT/'repos/otel-cycle3-git-backed'
OUT=ROOT/'experiments/runs/cycle5-iteration09-source-v1'
REVISIONS=['eb3fd1f7c0a3a65c59128a97ae644811369f6b1a','483280ca614433d6b107d25d05c9c99662e3dd04']
PATHS=['src/product-catalog/main.go',
       'src/frontend/pages/api/products/[productId]/index.ts',
       'src/frontend/pages/api/products/index.ts',
       'src/frontend/services/ProductCatalog.service.ts',
       'src/frontend/utils/Request.ts',
       'src/frontend/utils/telemetry/InstrumentationMiddleware.ts']


def git(*args):
    return subprocess.check_output(['git','--no-pager','--no-replace-objects','-C',str(REPO),*args],timeout=15)


def main():
    contents={}
    rows=[]
    for rev in REVISIONS:
        for path in PATHS:
            raw=git('show',f'{rev}:{path}')
            raw.decode('utf-8',errors='strict')
            if b'\0' in raw or len(raw)>262144: raise ValueError('Invalid reviewed text')
            relative=f'source/{rev}/{path}'
            contents[relative]=raw
            rows.append(dict(revision=rev,path=path,artifact=relative,bytes=len(raw),
                sha256=hashlib.sha256(raw).hexdigest(),
                role='build_correlated_catalog_source' if 'product-catalog' in path else 'reference_source_not_runtime_verified'))
    history=[]
    for rev in REVISIONS:
        parents=git('show','-s','--format=%P',rev).decode().strip().split()
        history.append(dict(revision=rev,parents=parents,
            subject=git('show','-s','--format=%s',rev).decode().strip(),
            scope='authored_experiment_history_not_enterprise_history'))
    diff=git('diff','--no-ext-diff','--no-textconv','--no-color',*REVISIONS,'--',*PATHS)
    OUT.mkdir(exist_ok=False)
    for relative,raw in contents.items():
        path=OUT/relative;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
    (OUT/'reviewed.diff').write_bytes(diff)
    result=dict(schema='aria.reviewed-source/v1',files=rows,history=history,
        diff_sha256=hashlib.sha256(diff).hexdigest(),full_repository=False,
        omitted_dependencies=True,source_scope='six reviewed files across catalog and frontend',
        temporal_claim='reference snapshots; deployment applicability requires separate evidence')
    (OUT/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    (OUT/'source.py').write_bytes(Path(__file__).read_bytes())
    print(json.dumps(dict(files=len(rows),full_repository=False,diff_bytes=len(diff))))


if __name__=='__main__': main()
