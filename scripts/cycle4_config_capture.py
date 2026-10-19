"""One local endpoint-configuration fault, with restart control and guarded cleanup."""
import json
import os
from pathlib import Path
import subprocess
import time
import uuid
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from aria.investigation.runtime_identity import runtime_identity
from aria.investigation.trace_capture import wait_for_traces
from scripts.cycle4_data_capture import SELECT

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / 'experiments/local-benchmark/otel-demo-v2'
OUT = ROOT / 'experiments/runs/cycle4-iteration16-config-journey-v1'
DOCKER = ['docker', '--context', 'colima-aria-benchmark']
GOOD, BAD = 'currency:7001', 'product-catalog:3550'


def overlay(endpoint):
    if endpoint not in (GOOD, BAD):
        raise ValueError('Endpoint outside scoped experiment')
    return {'services': {'frontend': {'environment': {'CURRENCY_ADDR': endpoint}}}}


def public_identity(info):
    result = runtime_identity(info)
    endpoints = [v.split('=', 1)[1] for v in info['Config'].get('Env', []) if v.startswith('CURRENCY_ADDR=')]
    if result['service'] == 'frontend':
        if len(endpoints) != 1:
            raise ValueError('Ambiguous frontend endpoint')
        result['currency_addr'] = endpoints[0]
    return result


def request(currency):
    trace = uuid.uuid4().hex
    row = dict(trace_id=trace, currency=currency, at=datetime.now(timezone.utc).isoformat())
    req = Request(f'http://127.0.0.1:18080/api/products/OLJCESPC7Z?currencyCode={currency}',
                  headers={'traceparent': f'00-{trace}-{uuid.uuid4().hex[:16]}-01'})
    try:
        try:
            response = urlopen(req, timeout=8)
        except HTTPError as error:
            response = error
        with response:
            row.update(status=response.status, body=response.read().decode())
    except Exception as error:
        row['transport_error'] = type(error).__name__
    return row


def main():
    with urlopen('http://localhost:11434/api/ps', timeout=5) as response:
        if json.load(response)['models']:
            raise ValueError('Local model loaded')
    OUT.mkdir(exist_ok=False)
    def save(name, value):
        (OUT / name).write_text(json.dumps(value, indent=2) + '\n')
    (OUT / 'runner.py').write_bytes(Path(__file__).read_bytes())
    env = {**os.environ, 'DOCKER_CONTEXT': 'colima-aria-benchmark'}
    events, phases = [], []
    def command(args):
        p = subprocess.run(args, env=env, capture_output=True, text=True, timeout=180)
        events.append(dict(command=args, exit=p.returncode, stdout=p.stdout, stderr=p.stderr))
        save('commands.json', events)
        p.check_returncode()
        return p.stdout
    flags = (LAB / 'flagd/demo.flagd.json').read_bytes()
    if json.loads(flags)['flags']['productCatalogFailure']['defaultVariant'] != 'off':
        raise ValueError('Failure flag enabled')
    builds = json.loads((ROOT / 'experiments/runs/cycle3-iteration19-git-images-v1/builds.json').read_text())
    baseline = next(b for b in builds if b['variant'] == 'baseline' and b['exit_code'] == 0)
    save('catalog-overlay.json', {'services': {'product-catalog': {'image': baseline['image_inspect']['Id'], 'pull_policy': 'never'}}})
    save('endpoint.json', overlay(GOOD))
    # Only this new experiment-owned repo is committed. The user's repo is untouched.
    history = OUT / 'config-history'; history.mkdir()
    command(['git', 'init', str(history)])
    commits = {}
    for label, endpoint in (('baseline', GOOD), ('candidate', BAD)):
        (history / 'frontend.json').write_text(json.dumps(overlay(endpoint), indent=2) + '\n')
        command(['git', '-C', str(history), 'add', 'frontend.json'])
        command(['git', '-C', str(history), '-c', 'user.name=ARIA Synthetic Experiment',
                 '-c', 'user.email=aria@example.invalid', '-c', 'commit.gpgsign=false',
                 'commit', '-m', f'Record {label} frontend endpoint configuration'])
        commits[label] = command(['git', '-C', str(history), 'rev-parse', 'HEAD']).strip()
    save('config-commits.json', commits)
    compose = ['docker-compose', '-f', str(LAB / 'compose.locked.json'), '-f', str(LAB / 'compose.resources.yaml'),
               '-f', str(OUT / 'catalog-overlay.json'), '-f', str(OUT / 'endpoint.json'), '-p', 'aria-otel']
    def identity(service):
        ids = command(DOCKER + ['ps', '-q', '--filter', 'label=com.docker.compose.project=aria-otel',
                               '--filter', f'label=com.docker.compose.service={service}']).split()
        if len(ids) != 1: raise ValueError('Ambiguous service identity')
        return public_identity(json.loads(command(DOCKER + ['inspect', ids[0]]))[0])
    def state(): return {s: identity(s) for s in ('frontend', 'currency', 'product-catalog', 'postgresql')}
    def database():
        return command(DOCKER + ['exec', identity('postgresql')['container_id'], 'psql', '-X', '-U', 'root',
                                '-d', 'otel', '-At', '-c', SELECT])
    failure = cleanup_error = None
    changed = False; restored = False
    try:
        command(compose + ['up', '-d', '--no-build'])
        original_db = database()
        save('original-database.json', original_db)
        original_images = None
        for phase in ('baseline', 'restart_control', 'fault', 'recovery'):
            endpoint = BAD if phase == 'fault' else GOOD
            save('endpoint.json', overlay(endpoint))
            if phase != 'baseline':
                changed = True  # set before the command, including partial failure
                command(compose + ['up', '-d', '--no-deps', '--no-build', '--force-recreate', 'frontend'])
            row = dict(phase=phase, start=datetime.now(timezone.utc).isoformat(), requests=[], readiness=[],
                       config_commit=commits['candidate' if phase == 'fault' else 'baseline'])
            phases.append(row)
            for _ in range(30):
                probes = [request(c) for c in (('USD',) if phase == 'fault' else ('USD', 'EUR'))]
                row['readiness'].extend(probes); save('phases.json', phases)
                if all(p.get('status') == 200 for p in probes): break
                time.sleep(1)
            else: raise ValueError(f'{phase} readiness failed')
            row['runtime_before'] = state()
            if row['runtime_before']['frontend']['currency_addr'] != endpoint: raise ValueError('Wrong deployed endpoint')
            images = {s: r['image_id'] for s, r in row['runtime_before'].items()}
            if original_images is None: original_images = images
            if images != original_images: raise ValueError('Application images changed')
            row['database_before'] = database()
            if row['database_before'] != original_db: raise ValueError('Catalog data changed')
            for _ in range(3):
                row['requests'].extend(request(c) for c in ('USD', 'EUR'))
                save('phases.json', phases)
            print(f'{phase}: requests captured; collecting telemetry for65s', flush=True)
            for _ in range(65): time.sleep(1)
            row['runtime_after'] = state(); row['database_after'] = database()
            if row['runtime_before'] != row['runtime_after'] or row['database_after'] != original_db:
                raise ValueError('Runtime/data drift inside phase')
            raw, row['trace_barrier'] = wait_for_traces(lambda: (LAB / 'telemetry/traces.jsonl').read_bytes(),
                                                      [r['trace_id'] for r in row['requests']])
            for signal in ('traces', 'logs', 'metrics'):
                data = raw if signal == 'traces' else (LAB / f'telemetry/{signal}.jsonl').read_bytes()
                (OUT / f'{phase}-{signal}.jsonl').write_bytes(data[:data.rfind(b'\n') + 1])
            log_stdout = command(DOCKER + ['logs', '--since', row['start'],
                                          row['runtime_before']['frontend']['container_id']])
            save(f'{phase}-frontend-log-streams.json', {'stdout': log_stdout, 'stderr': events[-1]['stderr']})
            row['end'] = datetime.now(timezone.utc).isoformat(); save('phases.json', phases)
            if not row['trace_barrier']['complete']: raise ValueError('Missing request traces')
        restored = identity('frontend')['currency_addr'] == GOOD
    except Exception as error:
        failure = f'{type(error).__name__}: {error}'
    finally:
        try:
            save('endpoint.json', overlay(GOOD))
            if changed and not restored:
                command(compose + ['up', '-d', '--no-deps', '--no-build', '--force-recreate', 'frontend'])
                restored = identity('frontend')['currency_addr'] == GOOD
        except Exception as error:
            cleanup_error = f'{type(error).__name__}: {error}'
        save('status.json', dict(failure=failure, cleanup_error=cleanup_error, configuration_restored=restored,
                                flags_unchanged=(LAB / 'flagd/demo.flagd.json').read_bytes() == flags,
                                captured=failure is None, admission='pending independent analysis'))
    print((OUT / 'status.json').read_text(), flush=True)


if __name__ == '__main__': main()
