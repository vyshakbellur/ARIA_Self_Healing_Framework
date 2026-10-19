"""Bounded real lock journey in an isolated adaptation; no model calls."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import time
import uuid
import requests
from scripts.cycle5_prepare_coroot import ROOT,LAB,OUT

DOCKER=['docker','--context','colima-aria-coroot']
COMPOSE=['docker-compose','-f',str(LAB/'compose.json')]
ENV={**os.environ,'DOCKER_CONTEXT':'colima-aria-coroot'}
PROJECT='aria-coroot-c5'


def now():return datetime.now(timezone.utc).isoformat()


def command(args,timeout=60):
    return subprocess.check_output(args,env=ENV,text=True,timeout=timeout).strip()


def save(name,value):
    (OUT/name).write_text(json.dumps(value,indent=2)+'\n')


def termination_sql(pid,name,started):
    if type(pid) is not int or pid<=0 or not re.fullmatch(r'aria-c5-[0-9a-f]{32}',name):
        raise ValueError('Invalid owned session')
    if not isinstance(started,str) or not re.fullmatch(r'[0-9T:+. Z-]+',started):
        raise ValueError('Invalid backend start fingerprint')
    return (f"SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE pid={pid} "
        f"AND application_name='{name}' AND backend_start='{started}'::timestamptz "
        "AND datname='products' AND pid<>pg_backend_pid()")


def main():
    if (OUT/'status.json').exists():raise FileExistsError('Capture already attempted')
    state=dict(started_at=now(),admitted=False,cleanup_errors=[],phases=[])
    save('status.json',state)
    lock=None;owner=None;db=None
    def sql(query):
        return command(DOCKER+['exec',db,'psql','-X','-qAt','-v','ON_ERROR_STOP=1','-U','postgres','-d','products','-c',query],20)
    def evidence():
        return dict(at=now(),activity=json.loads(sql("SELECT COALESCE(json_agg(s),'[]') FROM (SELECT pid,application_name,backend_start,state,wait_event_type,wait_event,query,pg_blocking_pids(pid) AS blockers FROM pg_stat_activity WHERE datname='products' AND pid<>pg_backend_pid()) s")),
            locks=json.loads(sql("SELECT COALESCE(json_agg(s),'[]') FROM (SELECT l.pid,l.mode,l.granted,c.relname FROM pg_locks l LEFT JOIN pg_class c ON c.oid=l.relation WHERE c.relname='products') s")))
    def request(_):
        trace=uuid.uuid4().hex;parent=uuid.uuid4().hex[:16];at=now();start=time.monotonic()
        try:
            r=requests.get('http://127.0.0.1:18089/api/products/1',
                headers={'traceparent':f'00-{trace}-{parent}-01'},timeout=38)
            return dict(trace_id=trace,at=at,status=r.status_code,body=r.text,elapsed_seconds=time.monotonic()-start)
        except requests.RequestException as exc:
            return dict(trace_id=trace,at=at,status=None,error=type(exc).__name__,elapsed_seconds=time.monotonic()-start)
    def phase(label):
        p=dict(phase=label,start=now(),before=evidence())
        with ThreadPoolExecutor(max_workers=4) as pool:
            futures=[pool.submit(request,i) for i in range(4)]
            time.sleep(2)
            p['during']=evidence()
            p['requests']=[f.result() for f in futures]
        time.sleep(8) # >= one declared5s export interval, not a claim of complete arrival.
        p.update(end=now(),after=evidence())
        state['phases'].append(p);save('phases.json',state['phases'])
        print(json.dumps(dict(phase=label,statuses=[r['status'] for r in p['requests']])),flush=True)
        return p
    try:
        existing=command(DOCKER+['ps','-aq','--filter','label=com.docker.compose.project='+PROJECT])
        if existing:raise RuntimeError('Fresh project required; found containers')
        command(COMPOSE+['up','-d','--no-build'],180)
        db=command(COMPOSE+['ps','-q','postgres'])
        deadline=time.monotonic()+100
        while True:
            try:
                if sql("SELECT count(*) FROM information_schema.tables WHERE table_name='products'")=='1':break
            except subprocess.SubprocessError:pass
            if time.monotonic()>deadline:raise RuntimeError('Catalog startup failed')
            time.sleep(2)
        sql("INSERT INTO products(name,description,category,price,sku,metadata,image_url) VALUES ('Sample','Public lab','test',12.30,'SKU1','{}','sample.png')")
        deadline=time.monotonic()+40
        while True:
            try:
                if requests.get('http://127.0.0.1:18089/api/products/1',timeout=3).status_code==200:break
            except requests.RequestException:pass
            if time.monotonic()>deadline:raise RuntimeError('Gateway readiness failed')
            time.sleep(2)
        ids=command(COMPOSE+['ps','-q']).splitlines()
        raw=json.loads(command(DOCKER+['inspect',*ids]))
        save('runtime-before.json',[dict(container_id=r['Id'],name=r['Name'],image_id=r['Image'],started_at=r['State']['StartedAt'],
            service=r['Config']['Labels']['com.docker.compose.service']) for r in raw])
        save('database-before.json',sql('SELECT row_to_json(p) FROM products p ORDER BY id'))
        baseline=phase('baseline')
        if any(r['status']!=200 for r in baseline['requests']):raise RuntimeError('Baseline failed')
        name='aria-c5-'+uuid.uuid4().hex
        lock=subprocess.Popen(DOCKER+['exec','-e','PGAPPNAME='+name,db,'psql','-X','-qAt','-v','ON_ERROR_STOP=1',
            '-U','postgres','-d','products','-c',"BEGIN; SET LOCAL statement_timeout='120s'; LOCK TABLE products IN ACCESS EXCLUSIVE MODE; SELECT pg_sleep(110); COMMIT;"],
            env=ENV,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        deadline=time.monotonic()+15
        while time.monotonic()<deadline:
            candidates=[r for r in evidence()['activity'] if r['application_name']==name and r['wait_event']=='PgSleep']
            if len(candidates)==1:owner=candidates[0];break
            time.sleep(.5)
        if owner is None:raise RuntimeError('Lock acquisition not observed')
        fault=phase('fault')
        release=sql(termination_sql(owner['pid'],name,owner['backend_start']))
        if release!='t':raise RuntimeError('Owned-session termination not confirmed')
        lock.communicate(timeout=10);owner=None
        recovery=phase('recovery')
        save('database-after.json',sql('SELECT row_to_json(p) FROM products p ORDER BY id'))
        checks=dict(baseline_ok=all(r['status']==200 for r in baseline['requests']),
            fault_server_errors=all(r['status'] in (500,502,503,504) for r in fault['requests']),
            observed_blockers=any(r['blockers'] and r['wait_event_type']=='Lock' for r in fault['during']['activity']),
            recovery_ok=all(r['status']==200 for r in recovery['requests']),
            data_unchanged=(OUT/'database-before.json').read_bytes()==(OUT/'database-after.json').read_bytes())
        state['checks']=checks;state['admitted']=all(checks.values())
    except Exception as exc:
        state['failure']=type(exc).__name__+': '+str(exc)
    finally:
        if owner is not None and db:
            try:state['cleanup_release']=sql(termination_sql(owner['pid'],owner['application_name'],owner['backend_start']))
            except Exception as exc:state['cleanup_errors'].append(type(exc).__name__)
        if lock is not None:
            try:
                stdout,stderr=lock.communicate(timeout=125)
                save('lock-process.json',dict(exit_code=lock.returncode,stdout=stdout,stderr=stderr))
            except Exception as exc:state['cleanup_errors'].append(type(exc).__name__)
        try:
            (OUT/'container-logs.txt').write_text(command(COMPOSE+['logs','--no-color','--timestamps'],30))
            command(COMPOSE+['stop','-t','10'],60)
        except Exception as exc:state['cleanup_errors'].append(type(exc).__name__)
        state['finished_at']=now();save('status.json',state)
        print(json.dumps({k:v for k,v in state.items() if k!='phases'}),flush=True)
    if not state['admitted'] or state['cleanup_errors']:raise SystemExit(1)


if __name__=='__main__':main()
