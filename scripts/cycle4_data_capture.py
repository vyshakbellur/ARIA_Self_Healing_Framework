"""Bounded local data-fault journey; no model inference or production access."""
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

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / 'experiments/local-benchmark/otel-demo-v2'
OUT = ROOT / 'experiments/runs/cycle4-iteration8-data-journey-v1'
DOCKER = ['docker', '--context', 'colima-aria-benchmark']
TARGET, CONTROL = 'OLJCESPC7Z', 'L9ECAV7KIM'
SELECT = 'SELECT id,price_currency_code,price_units,price_nanos FROM catalog.products ORDER BY id'


def mutation_sql(before, after):
    if (type(before), type(after)) != (int, int) or (before, after) not in {(101, 10100), (10100, 101)}:
        raise ValueError('Only the scoped reversible price change is allowed')
    # An exception rolls the entire DO statement back, including wrong row counts.
    return f"""DO $aria$ DECLARE n integer; BEGIN
      UPDATE catalog.products SET price_units={after}
      WHERE id='{TARGET}' AND price_currency_code='USD'
        AND price_units={before} AND price_nanos=960000000;
      GET DIAGNOSTICS n = ROW_COUNT;
      IF n <> 1 THEN RAISE EXCEPTION 'Expected exactly one guarded row, got %', n; END IF;
    END $aria$;"""


def changed_snapshot(original):
    lines = original.splitlines()
    old = f'{TARGET}|USD|101|960000000'
    if lines.count(old) != 1 or lines.count(f'{CONTROL}|USD|21|950000000') != 1:
        raise ValueError('Unexpected baseline prices')
    if sum(line.startswith(TARGET + '|') for line in lines) != 1:
        raise ValueError('Ambiguous target')
    return original.replace(old, f'{TARGET}|USD|10100|960000000')


def restoration_needed(current, original):
    if current == original:
        return False
    if current != changed_snapshot(original):
        raise ValueError('Unexpected database change; refuse blind restoration')
    return True


def main():
    with urlopen('http://localhost:11434/api/ps', timeout=5) as response:
        if json.load(response)['models']:
            raise ValueError('Unload local models before benchmark')
    flags = (LAB / 'flagd/demo.flagd.json').read_bytes()
    if json.loads(flags)['flags']['productCatalogFailure']['defaultVariant'] != 'off':
        raise ValueError('Catalog failure flag must be off')
    OUT.mkdir(exist_ok=False)
    def save(name, obj):
        (OUT / name).write_text(json.dumps(obj, indent=2) + '\n')
    builds = json.loads((ROOT / 'experiments/runs/cycle3-iteration19-git-images-v1/builds.json').read_text())
    baseline = next(b for b in builds if b['variant'] == 'baseline' and b['exit_code'] == 0)
    save('source-builds.json', builds)
    save('overlay.json', {'services': {'product-catalog': {'image': baseline['image_inspect']['Id'], 'pull_policy': 'never'}}})
    (OUT / 'runner.py').write_text(Path(__file__).read_text())
    env = {**os.environ, 'DOCKER_CONTEXT': 'colima-aria-benchmark'}
    compose = ['docker-compose', '-f', str(LAB / 'compose.locked.json'), '-f', str(LAB / 'compose.resources.yaml'),
               '-f', str(OUT / 'overlay.json'), '-p', 'aria-otel']
    events, phases = [], []
    def command(args):
        p = subprocess.run(args, env=env, capture_output=True, text=True, timeout=180)
        events.append(dict(command=args, exit=p.returncode, stdout=p.stdout, stderr=p.stderr))
        save('commands.json', events)
        p.check_returncode()
        return p.stdout
    def identity(service):
        ids = command(DOCKER + ['ps', '-q', '--filter', 'label=com.docker.compose.project=aria-otel',
                               '--filter', f'label=com.docker.compose.service={service}']).split()
        if len(ids) != 1:
            raise ValueError('Ambiguous service identity')
        return runtime_identity(json.loads(command(DOCKER + ['inspect', ids[0]]))[0])
    def sql(query):
        if identity('postgresql')['container_id'] != db['container_id']:
            raise ValueError('Database instance changed')
        return command(DOCKER + ['exec', db['container_id'], 'psql', '-X', '-v', 'ON_ERROR_STOP=1', '-U', 'root', '-d', 'otel', '-At', '-c', query])
    def request(product):
        trace = uuid.uuid4().hex
        row = dict(trace_id=trace, product=product, at=datetime.now(timezone.utc).isoformat())
        req = Request(f'http://127.0.0.1:18080/api/products/{product}?currencyCode=USD',
                      headers={'traceparent': f'00-{trace}-{uuid.uuid4().hex[:16]}-01'})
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
    original = None
    failure, cleanup_error, restored = None, None, False
    try:
        command(compose + ['up', '-d', '--no-build'])
        db = identity('postgresql')
        original = sql(SELECT)
        expected_changed = changed_snapshot(original)
        save('original-database.json', original)
        # Integration negative control: restoration predicate must match zero rows
        # on healthy data, abort the statement and leave the table unchanged.
        try:
            sql(mutation_sql(10100, 101))
        except subprocess.CalledProcessError as error:
            if 'Expected exactly one guarded row, got 0' not in error.stderr:
                raise
        else:
            raise ValueError('Zero-row mutation unexpectedly succeeded')
        if sql(SELECT) != original:
            raise ValueError('Negative-control transaction altered data')
        save('sql-negative-control.json', {'zero_rows_rejected': True, 'database_unchanged': True})
        for phase in ('baseline', 'fault', 'recovery'):
            if phase == 'fault':
                sql(mutation_sql(101, 10100))
            elif phase == 'recovery':
                sql(mutation_sql(10100, 101))
            row = dict(phase=phase, start=datetime.now(timezone.utc).isoformat(), requests=[], transitions=[])
            phases.append(row)
            row['runtime_before'] = identity('product-catalog')
            if row['runtime_before']['image_id'] != baseline['image_inspect']['Id']:
                raise ValueError('Wrong deployed image')
            row['database_before'] = sql(SELECT)
            if row['database_before'] != (expected_changed if phase == 'fault' else original):
                raise ValueError('Wrong database state')
            for attempt in range(30):
                probes = [request(p) for p in (TARGET, CONTROL)]
                row['transitions'].append(probes)
                save('phases.json', phases)
                if all(p.get('status') == 200 for p in probes):
                    break
                time.sleep(1)
            else:
                raise ValueError('HTTP readiness failed')
            for _ in range(3):
                row['requests'].extend(request(p) for p in (TARGET, CONTROL))
                save('phases.json', phases)
            print(f'{phase}: waiting90s for periodic telemetry', flush=True)
            for _ in range(90):
                time.sleep(1)
            row['runtime_after'] = identity('product-catalog')
            row['database_after'] = sql(SELECT)
            if row['runtime_before'] != row['runtime_after'] or row['database_before'] != row['database_after']:
                raise ValueError('Runtime/data changed inside phase')
            raw, row['trace_barrier'] = wait_for_traces(lambda: (LAB / 'telemetry/traces.jsonl').read_bytes(), [r['trace_id'] for r in row['requests']])
            if not row['trace_barrier']['complete']:
                raise ValueError('Missing traces')
            for signal in ('traces', 'logs', 'metrics'):
                data = raw if signal == 'traces' else (LAB / f'telemetry/{signal}.jsonl').read_bytes()
                (OUT / f'{phase}-{signal}.jsonl').write_bytes(data[:data.rfind(b'\n') + 1])
            row['end'] = datetime.now(timezone.utc).isoformat()
            save('phases.json', phases)
    except Exception as error:
        failure = f'{type(error).__name__}: {error}'
    finally:
        if original is not None:
            try:
                if restoration_needed(sql(SELECT), original):
                    sql(mutation_sql(10100, 101))
                restored = sql(SELECT) == original
            except Exception as error:
                cleanup_error = f'{type(error).__name__}: {error}'
        save('status.json', dict(failure=failure, cleanup_error=cleanup_error, database_restored=restored,
                                flags_unchanged=(LAB / 'flagd/demo.flagd.json').read_bytes() == flags,
                                captured=failure is None, business_assertions='pending_independent_analysis'))
    print((OUT / 'status.json').read_text(), flush=True)


if __name__ == '__main__':
    main()
