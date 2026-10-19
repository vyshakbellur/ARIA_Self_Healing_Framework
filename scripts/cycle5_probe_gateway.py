"""Isolate worker initialization from OTLP transport; public local smoke requests."""
import json
import subprocess
import time
import uuid
import argparse
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'experiments/runs/cycle5-iteration18-gateway-probe-v1'
DOCKER = ['docker', '--context', 'colima-aria-coroot']


def cmd(args):
    return subprocess.check_output(DOCKER+args, text=True, stderr=subprocess.STDOUT, timeout=40)


def main():
    global OUT
    parser = argparse.ArgumentParser()
    parser.add_argument('--worker-adapter', action='store_true')
    parser.add_argument('--outer-asgi', action='store_true')
    options = parser.parse_args()
    if options.outer_asgi:
        options.worker_adapter = True
    if options.worker_adapter:
        OUT = OUT.with_name('cycle5-iteration18-gateway-probe-v3')
    if options.outer_asgi:
        OUT = OUT.with_name('cycle5-iteration19-gateway-probe-v1')
    OUT.mkdir(exist_ok=False)
    results = []
    for workers, logging in ([(4, True)] if options.worker_adapter else [(4, False), (1, False), (1, True)]):
        name = f'aria-c5-probe18-w{workers}-l{int(logging)}'
        if options.worker_adapter:
            name += '-adapter-v3'
        if options.outer_asgi:
            name = 'aria-c5-probe19-outer'
        trace = uuid.uuid4().hex
        result = dict(workers=workers, logging_enabled=logging, trace_id=trace)
        started = False
        try:
            args = ['run', '-d', '--name', name, '--memory', '768m', '--cpus', '1',
                    '-p', '127.0.0.1:18090:8080']
            if options.worker_adapter:
                adapter = 'gateway_outer' if options.outer_asgi else 'gateway_instrumented'
                args += ['-v', str(ROOT/f'experiments/local-benchmark/coroot-cycle5/{adapter}.py')+f':/app/{adapter}.py:ro',
                         '-e', 'OTEL_PYTHON_LOG_CORRELATION=true', '-e', 'OTEL_PYTHON_LOG_LEVEL=info',
                         '-e', 'OTEL_PROPAGATORS=tracecontext,baggage']
            for key, value in dict(OTEL_TRACES_EXPORTER='console', OTEL_METRICS_EXPORTER='none',
                    OTEL_LOGS_EXPORTER='console', OTEL_SERVICE_NAME='api-gateway',
                    OTEL_BSP_SCHEDULE_DELAY='1000', OTEL_BLRP_SCHEDULE_DELAY='1000',
                    OTEL_PYTHON_LOGGING_AUTO_INSTRUMENTATION_ENABLED=str(logging).lower()).items():
                args += ['-e', f'{key}={value}']
            entry = ['uvicorn', adapter+':app'] if options.worker_adapter else ['opentelemetry-instrument','uvicorn','app:app']
            result['container_id'] = cmd(args+['aria-coroot/api-gateway:cycle5-17', *entry,'--host','0.0.0.0',
                '--port','8080','--workers',str(workers)]).strip()
            started = True
            for _ in range(25):
                try:
                    if requests.get('http://127.0.0.1:18090/openapi.json', timeout=2).status_code == 200:
                        break
                except requests.RequestException:
                    pass
                time.sleep(1)
            response = requests.get('http://127.0.0.1:18090/openapi.json',
                headers={'traceparent': f'00-{trace}-1234567890abcdef-01'}, timeout=5)
            result['status'] = response.status_code
            result['sent_traceparent'] = response.request.headers.get('traceparent')
            time.sleep(4)
            output = cmd(['logs', name])
            (OUT/f'{name}.log').write_text(output)
            result['trace_id_exported'] = trace in output
            result['console_span_records'] = output.count('"span_id":')
            result['console_log_records'] = output.count('"body":')
        except Exception as exc:
            result['error'] = type(exc).__name__ + ': ' + str(exc)
        finally:
            if started:
                (OUT/f'{name}-final.log').write_text(cmd(['logs', name]))
                cmd(['stop', '-t', '10', name])
                result['state'] = json.loads(cmd(['inspect', '--format', '{{json .State}}', name]))
            results.append(result)
            (OUT/'results.json').write_text(json.dumps(results, indent=2)+'\n')
            print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
