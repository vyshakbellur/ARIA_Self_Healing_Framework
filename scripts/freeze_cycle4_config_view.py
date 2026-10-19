"""Freeze a pre-repair configuration evidence library without model inference."""
import hashlib
import json
from pathlib import Path
import subprocess
from aria.investigation.config_observation import build_config_observation
from aria.investigation.pilot_library import PilotLibrary
from aria.investigation.trace_identity_query import TraceIdentityQuery


def main():
    root = Path(__file__).resolve().parents[1]
    capture = root / 'experiments/runs/cycle4-iteration16-config-journey-v1'
    out = root / 'experiments/runs/cycle4-iteration17-config-view-v1'
    if not json.loads((capture / 'independent-admission.json').read_text())['admitted']: raise ValueError('Unadmitted capture')
    def hashes(): return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in capture.iterdir() if p.is_file()}
    before = hashes()
    observation = build_config_observation(capture)
    documents = {'observation/'+k:json.dumps(v,indent=2,ensure_ascii=True) for k,v in observation.items()}
    def git(repo, *args): return subprocess.check_output(['git','-C',str(repo),*args],text=True,timeout=10)
    history = capture / 'config-history'
    revisions = sorted({r['recorded_configuration_revision'] for r in observation['configuration_observations']})
    for revision in revisions:
        documents['config_git/'+revision] = git(history,'show','--format=fuller','--no-ext-diff',revision)
        documents['config_source/'+revision] = git(history,'show',revision+':frontend.json')
    revision = 'b74a7bc7bbe66099c61951f42b24dab8b6f02d18'
    repo = root / 'repos/opentelemetry-demo-2.2.0'
    for path in ('src/frontend/services/ProductCatalog.service.ts','src/frontend/gateways/rpc/Currency.gateway.ts',
                 'src/frontend/gateways/rpc/ProductCatalog.gateway.ts','src/frontend/pages/api/products/[productId]/index.ts',
                 'src/currency/src/server.cpp'):
        documents['reference_source/'+revision+'/'+path] = git(repo,'show',revision+':'+path)
    library = PilotLibrary(documents)
    phases = json.loads((capture / 'phases.json').read_text())
    expected = {r['trace_id'] for p in phases[:3] for r in p['requests']}
    future = {r['trace_id'] for p in phases[3:] for r in p['requests']}
    serialized = json.dumps(library._docs)
    query = TraceIdentityQuery(observation)
    pages = []
    for trace in sorted(expected):
        offset = 0; pointers = []
        while True:
            page = query.query(trace,offset=offset)
            pointers.extend(r['source_pointer'] for r in page['records'])
            if page['next_offset'] is None: break
            offset = page['next_offset']
        pages.append(dict(trace_id=trace, span_pointers=pointers))
    checks = dict(requests_preserved={r['trace_id'] for r in observation['requests']} == expected,
        future_requests_excluded=all(t not in serialized for t in future),
        future_container_excluded=phases[3]['runtime_before']['frontend']['container_id'] not in serialized,
        no_phase_fields=all('phase' not in r for r in observation['windows']),
        captures_unchanged=before == hashes(),
        query_complete=all(len(p['span_pointers']) == sum(r['span']['traceId'] == p['trace_id'] for r in observation['spans']) for p in pages))
    if not all(checks.values()): raise ValueError(checks)
    out.mkdir(exist_ok=False)
    for name,value in [('observation',observation),('library',library._docs),('catalog',library.catalog()),
                       ('checks',checks),('query-pages',pages),('capture-hashes',before)]:
        (out / (name+'.json')).write_text(json.dumps(value,indent=2)+'\n')
    for source in (Path(__file__),root/'aria/investigation/config_observation.py',root/'aria/investigation/pilot_library.py',
                   root/'aria/investigation/trace_identity_query.py',root/'aria/investigation/operational_report.py'):
        (out/source.name).write_bytes(source.read_bytes())
    print(json.dumps(dict(checks=checks,documents=len(documents),counts={k:len(v) for k,v in observation.items() if isinstance(v,list)},
                         observation_bytes=len(json.dumps(observation).encode())),indent=2))


if __name__ == '__main__': main()
