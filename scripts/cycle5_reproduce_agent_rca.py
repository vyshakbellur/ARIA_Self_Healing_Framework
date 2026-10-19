"""Run unchanged upstream provider-free report recipe; preserve every comparison."""
import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'experiments/external/agent-rca-bench-cycle5-pinned'
OUT=ROOT/'experiments/runs/cycle5-iteration15-native-report-v1'
UV='/Users/vyshakathreya/.local/bin/uv'


def main():
    OUT.mkdir(exist_ok=False)
    generated=Path(subprocess.check_output(['mktemp','-d',str(OUT/'generated.XXXXXX')],text=True).strip())
    env={k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ('KEY','TOKEN','SECRET','PASSWORD'))}
    records=[]
    def run(args):
        p=subprocess.run(args,cwd=SOURCE,env=env,capture_output=True,text=True,timeout=180)
        records.append(dict(command=args,exit_code=p.returncode,stdout=p.stdout,stderr=p.stderr))
        (OUT/'commands.json').write_text(json.dumps(records,indent=2)+'\n')
        if p.returncode:raise RuntimeError(f'Command failed; inspect commands.json index{len(records)-1}')
    for suffix in ('','-two-model-extension','-six-model'):
        run(['shasum','-a','256','-c',f'artifacts/measurement/agent-rca-v34{suffix}-SHA256SUMS'])
    prefix=[UV,'run','--offline','--frozen']
    run(prefix+['python','-m','agent_rca_bench.split_rerun_release','compose',
        '--rerun','artifacts/measurement/agent-rca-v34-split-rerun.json','--output-dir',str(generated/'composed')])
    pairs=[('agent-rca-v34-composed-transfer.json',generated/'composed/four_model-transfer.json'),
           ('agent-rca-v34-two-model-extension-composed-transfer.json',generated/'composed/two_model_extension-transfer.json')]
    for suffix,cohort,suite in [('', 'four_model','four-model'),('-two-model-extension','two_model_extension','two-model-extension')]:
        stem='agent-rca-v34'+suffix
        run(prefix+['agent-rca','formal-suite-report',
            '--micro-artifact',f'artifacts/measurement/{stem}-micro.json',
            '--transfer-artifact',str(generated/f'composed/{cohort}-transfer.json'),
            '--suite-protocol',f'fixtures/reference/agent-rca-v34-{suite}-suite.json',
            '--transfer-protocol',f'fixtures/reference/transfer-v34{suffix}-protocol.json',
            '--publication-metadata',f'artifacts/measurement/{stem}-publication.json',
            '--output-json',str(generated/(stem+'.json')),'--output-html',str(generated/(stem+'.html'))])
        pairs.extend((stem+ext,generated/(stem+ext)) for ext in ('.json','.html'))
    stem='agent-rca-v34-six-model'
    run(prefix+['agent-rca','formal-report-merge','--reports',str(generated/'agent-rca-v34.json'),
        str(generated/'agent-rca-v34-two-model-extension.json'),'--transfer-artifacts',
        str(generated/'composed/four_model-transfer.json'),str(generated/'composed/two_model_extension-transfer.json'),
        '--publication-metadata',f'artifacts/measurement/{stem}-publication.json',
        '--output-json',str(generated/(stem+'.json')),'--output-html',str(generated/(stem+'.html'))])
    pairs.extend((stem+ext,generated/(stem+ext)) for ext in ('.json','.html'))
    comparisons=[]
    for name,path in pairs:
        reference=SOURCE/'artifacts/measurement'/name
        run(['cmp',str(reference),str(path)])
        comparisons.append(dict(reference=name,generated=str(path.relative_to(OUT)),
            match=True,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    result=dict(status='eight_native_comparisons_passed',comparisons=comparisons,
                provider_calls=0,scope='published report reproduction, not agent execution')
    (OUT/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    (OUT/'source.py').write_bytes(Path(__file__).read_bytes())
    print(json.dumps(result))


if __name__=='__main__':main()
