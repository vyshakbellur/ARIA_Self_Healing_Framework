"""One bounded simultaneous-build development capture, no inference or repairs."""
import json
import argparse
import os
from pathlib import Path
import subprocess
import time
import uuid
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from aria.investigation.mixed_capture import make_overlay, classify_identity, SLOTS
from aria.investigation.runtime_identity import runtime_identity
from aria.investigation.trace_capture import wait_for_traces

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / 'experiments/local-benchmark/otel-demo-v2'
OUT = ROOT / 'experiments/runs/cycle3-iteration11-mixed-capture-v1'
DOCKER = ['docker', '--context', 'colima-aria-benchmark']


def main():
    global OUT
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path)
    parser.add_argument('--swap', action='store_true')
    parser.add_argument('--metric-dwell-seconds', type=int, default=0)
    parser.add_argument('--build-records', type=Path, default=ROOT/'experiments/runs/cycle2-iteration13-price-images-v1/builds.json')
    args = parser.parse_args()
    if not 0 <= args.metric_dwell_seconds <= 90:
        parser.error('Metric dwell must be between0 and90 seconds')
    if args.output is not None:
        OUT = args.output.resolve()
    with urlopen('http://localhost:11434/api/ps', timeout=5) as response:
        if json.load(response)['models']:
            raise ValueError('Local models must be unloaded')
    OUT.mkdir(exist_ok=False)
    def save(name, value):
        (OUT/name).write_text(json.dumps(value, indent=2)+'\n')
    builds = json.loads(args.build_records.read_text())
    images = {b['variant']: b['image_inspect']['Id'] for b in builds if b['exit_code'] == 0}
    assigned = ['mutant', 'baseline'] if args.swap else ['baseline', 'mutant']
    overlay = make_overlay(json.loads((LAB/'compose.locked.json').read_text()), [images[v] for v in assigned])
    save('evaluator-assignment.json', dict(zip(SLOTS, assigned)))
    save('overlay.json', overlay)
    save('source-builds.json', builds)
    (OUT/'runner.py').write_bytes(Path(__file__).read_bytes())
    services = list(overlay['services'])
    env = {**os.environ, 'DOCKER_CONTEXT': 'colima-aria-benchmark'}
    compose = ['docker-compose', '-f', str(LAB/'compose.locked.json'), '-f', str(LAB/'compose.resources.yaml'),
               '-f', str(OUT/'overlay.json'), '-p', 'aria-otel']
    events = []
    def command(args):
        result = subprocess.run(args, env=env, capture_output=True, text=True, timeout=180)
        events.append({'command': args, 'exit': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr})
        save('commands.json', events)
        result.check_returncode()
        return result.stdout
    def identity(service):
        ids = command(DOCKER+['ps','-q','--filter','label=com.docker.compose.project=aria-otel',
                                  '--filter',f'label=com.docker.compose.service={service}']).split()
        if len(ids) != 1:
            raise ValueError('Ambiguous runtime service')
        return runtime_identity(json.loads(command(DOCKER+['inspect',ids[0]]))[0])
    def request(slot, product):
        trace = uuid.uuid4().hex
        port = 18081 if slot == 'slot-a' else 18082
        req = Request(f'http://127.0.0.1:{port}/api/products/{product}?currencyCode=USD',
                      headers={'traceparent': f'00-{trace}-{uuid.uuid4().hex[:16]}-01'})
        with urlopen(req, timeout=5) as response:
            return {'slot':slot,'product':product,'trace_id':trace,'at':datetime.now(timezone.utc).isoformat(),
                    'status':response.status,'body':json.load(response)}
    failure = None
    stopped = False
    try:
        command(compose+['up','-d','--no-build'])
        for slot in SLOTS:
            for attempt in range(20):
                try:
                    request(slot,'L9ECAV7KIM')
                    break
                except Exception:
                    if attempt == 19:
                        raise RuntimeError('Readiness failed')
                    time.sleep(1)
        before = {slot:identity('catalog-'+slot) for slot in SLOTS}
        save('runtime-before.json',before)
        save('window-start.json', {'at':datetime.now(timezone.utc).isoformat()})
        flag_bytes = (LAB/'flagd/demo.flagd.json').read_bytes()
        save('feature-flags.json', json.loads(flag_bytes))
        db = identity('postgresql')
        sql = "SELECT id,price_currency_code,price_units,price_nanos FROM catalog.products ORDER BY id"
        database = command(DOCKER+['exec',db['container_id'],'psql','-U','root','-d','otel','-At','-c',sql])
        save('database-before.json', {'observed_at':datetime.now(timezone.utc).isoformat(),'query':sql,'rows':database})
        rows=[]
        for _ in range(3):
            for slot in SLOTS:
                for product in ('OLJCESPC7Z','L9ECAV7KIM'):
                    rows.append(request(slot,product))
                    save('requests.json',rows)
        if args.metric_dwell_seconds:
            print(f'Waiting {args.metric_dwell_seconds}s for periodic telemetry export', flush=True)
            for _ in range(args.metric_dwell_seconds):
                time.sleep(1)
        after = {slot:identity('catalog-'+slot) for slot in SLOTS}
        save('runtime-after.json',after)
        database_after = command(DOCKER+['exec',db['container_id'],'psql','-U','root','-d','otel','-At','-c',sql])
        save('database-after.json', {'observed_at':datetime.now(timezone.utc).isoformat(),'query':sql,'rows':database_after})
        if database != database_after or flag_bytes != (LAB/'flagd/demo.flagd.json').read_bytes():
            raise ValueError('Observed database or flag state changed during requests')
        if before != after:
            raise ValueError('Runtime changed during requests')
        raw, barrier = wait_for_traces(lambda:(LAB/'telemetry/traces.jsonl').read_bytes(),[r['trace_id'] for r in rows])
        (OUT/'traces.jsonl').write_bytes(raw)
        save('trace-barrier.json',barrier)
        for signal in ('logs','metrics'):
            data = (LAB/'telemetry'/f'{signal}.jsonl').read_bytes()
            (OUT/f'{signal}.jsonl').write_bytes(data[:data.rfind(b'\n')+1])
        save('window-end.json', {'at':datetime.now(timezone.utc).isoformat()})
        if not barrier['complete']:
            raise ValueError('Trace barrier incomplete')
        hosts = {r['trace_id']:set() for r in rows}
        for line in raw.splitlines():
            for resource in json.loads(line).get('resourceSpans',[]):
                attrs={a['key']:a['value'].get('stringValue') for a in resource.get('resource',{}).get('attributes',[])}
                if attrs.get('service.name') != 'product-catalog':
                    continue
                for scope in resource.get('scopeSpans',[]):
                    for span in scope.get('spans',[]):
                        if span['traceId'] in hosts:
                            hosts[span['traceId']].add(attrs.get('host.name'))
        checks=[]
        for row in rows:
            target=row['product']=='OLJCESPC7Z'
            faulty = assigned[SLOTS.index(row['slot'])] == 'mutant'
            price={'currencyCode':'USD','units':(10100 if faulty else 101) if target else 21,
                   'nanos':960000000 if target else 950000000}
            observed=hosts[row['trace_id']]
            assoc=classify_identity(next(iter(observed)),list(before.values())) if len(observed)==1 else {'status':'ambiguous'}
            checks.append({'trace_id':row['trace_id'],'price_pass':row['status']==200 and row['body']['priceUsd']==price,
                           'identity_pass':assoc.get('container_id')==before[row['slot']]['container_id'], 'association':assoc})
        save('checks.json',checks)
        if not all(c['price_pass'] and c['identity_pass'] for c in checks):
            raise ValueError('Business or identity gate failed')
    except Exception as error:
        failure=f'{type(error).__name__}: {error}'
    finally:
        try:
            command(compose+['stop',*services])
            stopped=True
        except Exception:
            pass
        save('status.json',{'failure':failure,'slot_services_stopped':stopped,'passed':failure is None and stopped})
    print((OUT/'status.json').read_text())


if __name__=='__main__':
    main()
