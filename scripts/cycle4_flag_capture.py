"""Baseline/flag/recovery capture using a per-run flag directory; no API inference."""
import json
import hashlib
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

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / 'experiments/local-benchmark/otel-demo-v2'
OUT = ROOT / 'experiments/runs/cycle4-iteration5-flag-journey-v1'
DOCKER = ['docker', '--context', 'colima-aria-benchmark']


def configured_flags(original, enabled):
    flags = json.loads(json.dumps(original))
    flag = flags['flags']['productCatalogFailure']
    if flag.get('targeting') or flag['variants'].get('on') is not True or flag['variants'].get('off') is not False:
        raise ValueError('Unsupported flag configuration')
    flag['defaultVariant'] = 'on' if enabled else 'off'
    return flags


def validate_flag_mount(path, shared_root):
    if not path.resolve().is_relative_to(shared_root.resolve()):
        raise ValueError('Flag directory is outside the VM-shared benchmark root')


def main():
    with urlopen('http://localhost:11434/api/ps', timeout=5) as response:
        if json.load(response)['models']:
            raise ValueError('Unload local models before benchmark')
    original_bytes = (LAB / 'flagd/demo.flagd.json').read_bytes()
    original = json.loads(original_bytes)
    if original['flags']['productCatalogFailure']['defaultVariant'] != 'off':
        raise ValueError('Original flag must be off')
    configured_flags(original, True)
    OUT.mkdir(exist_ok=False)
    flags_dir = LAB / 'cycle4-iteration5-flags'
    validate_flag_mount(flags_dir, ROOT / 'experiments/local-benchmark')
    flags_dir.mkdir(exist_ok=False)
    def save(name, value):
        (OUT / name).write_text(json.dumps(value, indent=2) + '\n')
    def flag_state(enabled):
        (flags_dir / 'demo.flagd.json').write_text(json.dumps(configured_flags(original, enabled), indent=2) + '\n')
    flag_state(False)
    builds = json.loads((ROOT / 'experiments/runs/cycle3-iteration19-git-images-v1/builds.json').read_text())
    baseline = next(b for b in builds if b['variant'] == 'baseline' and b['exit_code'] == 0)
    config = json.loads((LAB / 'compose.locked.json').read_text())
    volumes = config['services']['flagd']['volumes']
    mounts = [dict(v, source=str(flags_dir)) if v.get('target') == '/etc/flagd' else v for v in volumes]
    if not any(v.get('source') == str(flags_dir) and v.get('read_only') for v in mounts):
        raise ValueError('Expected scoped read-only flag mount')
    save('overlay.json', {'services': {'flagd': {'volumes': mounts}, 'product-catalog': {
        'image': baseline['image_inspect']['Id'], 'pull_policy': 'never'}}})
    save('source-builds.json', builds)
    (OUT / 'runner.py').write_text(Path(__file__).read_text())
    env = {**os.environ, 'DOCKER_CONTEXT': 'colima-aria-benchmark'}
    base = ['docker-compose', '-f', str(LAB / 'compose.locked.json'), '-f', str(LAB / 'compose.resources.yaml')]
    compose = base + ['-f', str(OUT / 'overlay.json'), '-p', 'aria-otel']
    events, phases = [], []
    def command(argv):
        p = subprocess.run(argv, env=env, text=True, capture_output=True, timeout=180)
        events.append({'command': argv, 'exit': p.returncode, 'stdout': p.stdout, 'stderr': p.stderr})
        save('commands.json', events)
        p.check_returncode()
        return p.stdout
    def identity(service):
        ids = command(DOCKER + ['ps', '-q', '--filter', 'label=com.docker.compose.project=aria-otel',
                               '--filter', f'label=com.docker.compose.service={service}']).split()
        if len(ids) != 1:
            raise ValueError('Ambiguous service identity')
        return runtime_identity(json.loads(command(DOCKER + ['inspect', ids[0]]))[0])
    def verify_shared_flags():
        image = config['services']['frontend']['image']
        digest = command(DOCKER + ['run', '--rm', '--pull', 'never', '--network', 'none',
            '--memory', '128m', '--cpus', '0.5', '--entrypoint', '/nodejs/bin/node',
            '--mount', f'type=bind,source={flags_dir},target=/check,readonly', image,
            '-e', 'console.log(require("crypto").createHash("sha256").update(require("fs").readFileSync("/check/demo.flagd.json")).digest("hex"))']).strip()
        if digest != hashlib.sha256((flags_dir / 'demo.flagd.json').read_bytes()).hexdigest():
            raise ValueError('Container-visible flag file differs from host file')
        return digest
    def request(product):
        trace = uuid.uuid4().hex
        req = Request(f'http://127.0.0.1:18080/api/products/{product}?currencyCode=USD',
                      headers={'traceparent': f'00-{trace}-{uuid.uuid4().hex[:16]}-01'})
        row = {'trace_id': trace, 'product': product, 'at': datetime.now(timezone.utc).isoformat()}
        try:
            try:
                response = urlopen(req, timeout=5)
            except HTTPError as error:
                response = error
            with response:
                row.update(status=response.status, body=response.read().decode())
        except Exception as error:
            row['transport_error'] = type(error).__name__
        return row
    failure, restored = None, False
    try:
        verify_shared_flags()
        command(compose + ['up', '-d', '--no-build'])
        for phase, enabled in [('baseline', False), ('fault', True), ('recovery', False)]:
            flag_state(enabled)
            row = {'phase': phase, 'flag_configuration': configured_flags(original, enabled),
                   'container_visible_flag_sha256': verify_shared_flags(),
                   'transitions': [], 'requests': [], 'start': datetime.now(timezone.utc).isoformat()}
            phases.append(row)
            # Preserve transition observations; they are not scored as stable samples.
            for attempt in range(30):
                probes = [request(p) for p in ('OLJCESPC7Z', 'L9ECAV7KIM')]
                row['transitions'].append(probes)
                save('phases.json', phases)
                target_ok = probes[0].get('status') == 500 if enabled else probes[0].get('status') == 200
                if target_ok and probes[1].get('status') == 200:
                    break
                time.sleep(1)
            else:
                raise ValueError('State convergence failed; retain observed statuses')
            row['runtime_before'] = identity('product-catalog')
            if row['runtime_before']['image_id'] != baseline['image_inspect']['Id']:
                raise ValueError('Unexpected deployed image')
            db = identity('postgresql')
            sql = 'SELECT id,price_currency_code,price_units,price_nanos FROM catalog.products ORDER BY id'
            row['database_before'] = command(DOCKER + ['exec', db['container_id'], 'psql', '-U', 'root', '-d', 'otel', '-At', '-c', sql])
            for _ in range(3):
                for product in ('OLJCESPC7Z', 'L9ECAV7KIM'):
                    row['requests'].append(request(product))
                    save('phases.json', phases)
            print(f'{phase}: waiting90s for periodic telemetry', flush=True)
            for _ in range(90):
                time.sleep(1)
            row['runtime_after'] = identity('product-catalog')
            row['database_after'] = command(DOCKER + ['exec', db['container_id'], 'psql', '-U', 'root', '-d', 'otel', '-At', '-c', sql])
            if row['runtime_before'] != row['runtime_after'] or row['database_before'] != row['database_after']:
                raise ValueError('Runtime/data changed inside phase')
            raw, barrier = wait_for_traces(lambda: (LAB / 'telemetry/traces.jsonl').read_bytes(), [r['trace_id'] for r in row['requests']])
            row['trace_barrier'] = barrier
            if not barrier['complete']:
                raise ValueError('Missing phase request traces')
            for signal in ('traces', 'logs', 'metrics'):
                data = raw if signal == 'traces' else (LAB / f'telemetry/{signal}.jsonl').read_bytes()
                (OUT / f'{phase}-{signal}.jsonl').write_bytes(data[:data.rfind(b'\n')+1])
            row['end'] = datetime.now(timezone.utc).isoformat()
            save('phases.json', phases)
    except Exception as error:
        failure = f'{type(error).__name__}: {error}'
        for signal in ('traces', 'logs', 'metrics'):
            path = LAB / f'telemetry/{signal}.jsonl'
            if path.exists():
                data = path.read_bytes()
                (OUT / f'failure-{signal}.jsonl').write_bytes(data[:data.rfind(b'\n')+1])
        try:
            command(DOCKER + ['logs', '--tail', '100', identity('flagd')['container_id']])
        except Exception:
            pass
    finally:
        flag_state(False)
        try:
            command(base + ['-p', 'aria-otel', 'up', '-d', '--no-deps', '--no-build', 'flagd'])
            info = json.loads(command(DOCKER + ['inspect', identity('flagd')['container_id']]))[0]
            restored = ((LAB / 'flagd/demo.flagd.json').read_bytes() == original_bytes
                        and any(m.get('Destination') == '/etc/flagd' and m.get('Source') == str(LAB / 'flagd')
                                for m in info.get('Mounts', [])))
        except Exception as error:
            events.append({'cleanup_error': type(error).__name__})
            save('commands.json', events)
        save('status.json', {'failure': failure, 'original_flag_mount_restored': restored,
                            'captured': failure is None, 'business_assertions': 'pending_independent_analysis'})
    print((OUT / 'status.json').read_text(), flush=True)


if __name__ == '__main__':
    main()
