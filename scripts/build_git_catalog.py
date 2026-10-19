"""Fresh local images from explicit Git objects; no working-tree reads as source."""
import io
import json
import hashlib
from pathlib import Path
import subprocess
import tarfile

ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT/'repos/otel-cycle3-git-backed'
REFS={'baseline':'eb3fd1f7c0a3a65c59128a97ae644811369f6b1a',
      'mutant':'483280ca614433d6b107d25d05c9c99662e3dd04'}


def main():
    out=ROOT/'experiments/runs/cycle3-iteration19-git-images-v1'
    out.mkdir(exist_ok=False)
    records=[]
    for variant,revision in REFS.items():
        names=['Dockerfile','go.mod','go.sum','main.go','genproto/oteldemo/demo.pb.go','genproto/oteldemo/demo_grpc.pb.go']
        contents={name:subprocess.check_output(['git','-C',str(REPO),'show',f'{revision}:src/product-catalog/{name}']) for name in names}
        stream=io.BytesIO()
        with tarfile.open(fileobj=stream,mode='w') as archive:
            for name,data in sorted(contents.items()):
                info=tarfile.TarInfo(name);info.size=len(data)
                archive.addfile(info,io.BytesIO(data))
        wire=stream.getvalue()
        (out/f'{variant}.tar').write_bytes(wire)
        record={'variant':variant,'revision':revision,'context_sha256':hashlib.sha256(wire).hexdigest(),
                'source_hashes':{n:hashlib.sha256(d).hexdigest() for n,d in contents.items()}}
        records.append(record)
        tag=f'aria-local/catalog-cycle3-19:{variant}'
        try:
            run=subprocess.run(['docker','--context','colima-aria-benchmark','build','-t',tag,'-'],input=wire,capture_output=True,timeout=600)
            (out/f'{variant}.log').write_bytes(run.stdout+run.stderr)
            record['exit_code']=run.returncode
            if run.returncode==0:
                record['image_inspect']=json.loads(subprocess.check_output(['docker','--context','colima-aria-benchmark','image','inspect',tag]))[0]
        except subprocess.TimeoutExpired:
            record['exit_code']='timeout'
        (out/'builds.json').write_text(json.dumps(records,indent=2)+'\n')
        if record['exit_code']!=0:
            break
    print(json.dumps({'built':len(records)==2 and all(r['exit_code']==0 for r in records),'runtime_verified':False}),flush=True)


if __name__=='__main__':
    main()
