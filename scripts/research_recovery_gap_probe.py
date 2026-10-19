"""Read-only pinned verifier probes. No upstream imports, containers or model calls."""
import ast
import contextlib
import hashlib
import io
import json
from pathlib import Path
from types import SimpleNamespace as NS
from urllib.request import urlopen

PIN = 'f579d32279188ea9e5843877d3311d8d7b4ea2c3'
URL = f'https://raw.githubusercontent.com/LLM4AIOps/MicroRemed/{PIN}/chaos/check_status.py'
ROOT = Path(__file__).resolve().parents[1]


def main():
    raw = urlopen(URL, timeout=30).read()
    tree = ast.parse(raw)
    names = {'get_pod_list', 'check_pod_running_and_ready', 'parse_cpu_to_millicores',
             'get_container_cpu_limit_millicores', 'check_cpu_stress_recovered',
             'check_config_error_recovered'}
    functions = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in functions} == names
    pod = NS(metadata=NS(name='p', deletion_timestamp=None),
             status=NS(phase='Running', conditions=[NS(type='Ready', status='True')]),
             spec=NS(containers=[NS(name='app', resources=NS(limits={}))]))
    api = NS(list_namespaced_pod=lambda *a, **k: NS(items=[pod]))
    calls = []

    def fake_run(args, **kwargs):
        calls.append(args)
        return NS(returncode=0, stdout='POD NAME CPU MEMORY\np app 999m 10Mi\n', stderr='')

    clock = iter(range(1000))
    scope = {'CoreV1Api': object, 'START_TIMEOUT': 300, 'START_CHECK_INTERVAL': 10,
             'TIMEOUT': 10, 'INTERVAL': 2,
             'time': NS(time=lambda: next(clock), sleep=lambda _: None),
             'subprocess': NS(run=fake_run)}
    exec(compile(ast.Module(body=functions, type_ignores=[]), URL, 'exec'), scope)
    missing_ready = NS(metadata=pod.metadata, status=NS(phase='Running', conditions=[]))
    with contextlib.redirect_stdout(io.StringIO()) as output:
        absent_ready = scope['check_pod_running_and_ready'](missing_ready)
        missing_limit = scope['check_cpu_stress_recovered'](api, 'test', 'app=x', timeout=10)
    assert absent_ready is True and missing_limit is True
    # A separate branch probe: substitute only the two called resource predicates.
    invoked = []
    scope['check_cpu_stress_recovered'] = lambda *a: invoked.append('cpu') or True
    scope['check_memory_stress_recovered'] = lambda *a: invoked.append('memory') or True
    config_pass = scope['check_config_error_recovered'](api, 'test', 'app=x', timeout=10)
    assert config_pass is True and invoked == ['cpu', 'memory']
    result = dict(source_url=URL, source_sha256=hashlib.sha256(raw).hexdigest(),
                  selected_functions=sorted(names),
                  running_without_ready_condition_accepted=absent_ready,
                  cpu_without_limit_accepted=missing_limit,
                  config_resource_predicates_sufficient=config_pass,
                  config_predicates_called=invoked, intercepted_commands=calls,
                  stdout=output.getvalue(),
                  limitation='Isolated function probes with fake Kubernetes inputs; not live incidents, '
                  'not an upstream benchmark reproduction, not evidence of published score inflation.')
    out = ROOT / 'experiments/runs/recovery-gap-audit-2026-10-05-v1'
    out.mkdir(exist_ok=False)
    (out / 'verifier-probes.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
