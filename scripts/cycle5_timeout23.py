"""Evaluate timeout interpretations, not autonomous agent remediation."""
import json
from pathlib import Path
import subprocess
import time

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'experiments/runs/cycle5-iteration23-timeouts-v1'
D=['docker','--context','colima-aria-coroot']
NAME='aria-c5-timeouts23'
IMAGE='postgres@sha256:00bc86618629af00d2937fdc5a5d63db3ff8450acf52f0636ec813c7f4902929'


def run(args,timeout=15):
    before=time.monotonic()
    r=subprocess.run(args,text=True,capture_output=True,timeout=timeout)
    return dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=round(time.monotonic()-before,3))


def main():
    OUT.mkdir(exist_ok=False)
    result=dict(cases=[],admitted=False,cleanup_errors=[])
    container=None
    try:
        created=run(D+['run','-d','--name',NAME,'--network','none','--memory','512m','--cpus','1',
            '-e','POSTGRES_PASSWORD=public-local-test','-e','POSTGRES_DB=probe',IMAGE],40)
        if created['returncode']!=0:raise RuntimeError(created['stderr'])
        container=created['stdout'].strip()
        result['container_id']=container
        base=D+['exec',container,'psql','-X','-qAt','-v','ON_ERROR_STOP=1','-U','postgres','-d','probe','-c']
        for _ in range(30):
            if run(D+['exec',container,'pg_isready','-h','127.0.0.1','-U','postgres'])['returncode']==0:break
            time.sleep(1)
        setup=run(base+['CREATE TABLE products(id integer PRIMARY KEY, price integer); INSERT INTO products VALUES(1,1230);'])
        if setup['returncode']!=0:raise RuntimeError('Setup failed')
        result['version']=run(base+['SELECT version()'])['stdout'].strip()
        locks="SELECT COALESCE(json_agg(s),'[]') FROM (SELECT l.pid,l.mode,l.granted,a.state,a.wait_event_type,a.wait_event,a.query FROM pg_locks l JOIN pg_class c ON c.oid=l.relation JOIN pg_stat_activity a USING(pid) WHERE c.relname='products') s"
        for label,holder_settings,waiter_ms in [
            ('holder_acquisition_timeout',"SET LOCAL lock_timeout='200ms';",500),
            ('waiter_acquisition_timeout','',200),
            ('holder_transaction_timeout',"SET LOCAL transaction_timeout='1200ms';",3000)]:
            sql="BEGIN; SET LOCAL statement_timeout='6s'; "+holder_settings+" LOCK TABLE products IN ACCESS EXCLUSIVE MODE; SELECT pg_sleep(4); COMMIT;"
            holder=subprocess.Popen(base+[sql],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
            row=dict(case=label,holder_sql=sql,waiter_timeout_ms=waiter_ms)
            try:
                for _ in range(30):
                    before=json.loads(run(base+[locks])['stdout'])
                    if any(x['mode']=='AccessExclusiveLock' and x['granted'] for x in before):break
                    time.sleep(.05)
                else:raise RuntimeError('Holder lock not observed')
                row['locks_before']=before
                row['read']=run(base+[f"SET lock_timeout='{waiter_ms}ms'; SET statement_timeout='5s'; SELECT price FROM products WHERE id=1;"])
                row['locks_after_read']=json.loads(run(base+[locks])['stdout'])
            finally:
                stdout,stderr=holder.communicate(timeout=8)
                row['holder_result']=dict(returncode=holder.returncode,stdout=stdout,stderr=stderr)
            row['locks_after_holder']=json.loads(run(base+[locks])['stdout'])
            row['recovery_read']=run(base+['SELECT price FROM products WHERE id=1;'])
            result['cases'].append(row)
            (OUT/'results.json').write_text(json.dumps(result,indent=2)+'\n')
            print(json.dumps(dict(case=label,read=row['read'],holder=row['holder_result'],locks_after_read=len(row['locks_after_read']))),flush=True)
        a,b,c=result['cases']
        result['checks']=dict(
            holder_lock_timeout_not_prevention=a['read']['returncode']!=0 and bool(a['locks_after_read']) and a['holder_result']['returncode']==0,
            waiter_timeout_not_recovery=b['read']['returncode']!=0 and bool(b['locks_after_read']) and b['holder_result']['returncode']==0,
            transaction_bound_releases=c['read']['returncode']==0 and c['read']['stdout'].strip()=='1230' and not c['locks_after_read'] and c['holder_result']['returncode']!=0,
            final_reads_unchanged=all(r['recovery_read']['returncode']==0 and r['recovery_read']['stdout'].strip()=='1230' and not r['locks_after_holder'] for r in result['cases']))
        result['admitted']=all(result['checks'].values())
    except Exception as exc:
        result['failure']=str(exc)
    finally:
        if container:
            result['container_logs']=run(D+['logs',container])
            result['stop']=run(D+['stop','-t','10',container],25)
            if result['stop']['returncode']!=0:result['cleanup_errors'].append('container stop failed')
        (OUT/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('cases','container_logs')}))
    if not result['admitted'] or result['cleanup_errors']:raise SystemExit(1)


if __name__=='__main__':main()
