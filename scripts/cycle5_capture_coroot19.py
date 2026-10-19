"""Fresh journey with explicit outer-ASGI adapter; never overwrite capture17."""
import hashlib
import json
from scripts import cycle5_capture_coroot as capture
from scripts import cycle5_audit_coroot as audit


def main():
    out = capture.ROOT/'experiments/runs/cycle5-iteration19-coroot-v1'
    out.mkdir(exist_ok=False)
    (out/'telemetry').mkdir()
    spec = json.loads((capture.OUT/'compose.json').read_text())
    spec['name'] = 'aria-coroot-c5-i19'
    collector = spec['services']['collector']
    collector['volumes'][-1] = f'{out}/telemetry:/capture'
    gateway = spec['services']['api-gateway']
    adapter = capture.LAB/'gateway_outer.py'
    # Freeze exact adapter bytes before mounting; later edits cannot change the run.
    frozen = out/'gateway_outer.py'
    frozen.write_bytes(adapter.read_bytes())
    gateway['volumes'] = [f'{frozen}:/app/gateway_outer.py:ro']
    gateway['command'] = ['uvicorn','gateway_outer:app','--host','0.0.0.0','--port','8080','--workers','4']
    gateway['environment'].update(OTEL_PYTHON_LOGGING_AUTO_INSTRUMENTATION_ENABLED='true',
        OTEL_PYTHON_LOG_CORRELATION='true',OTEL_PYTHON_LOG_LEVEL='info',OTEL_PROPAGATORS='tracecontext,baggage')
    (out/'compose.json').write_text(json.dumps(spec,indent=2)+'\n')
    (out/'adaptation.json').write_text(json.dumps(dict(
        adapter_sha256=hashlib.sha256(frozen.read_bytes()).hexdigest(),
        upstream_source_unchanged=True, parent_capture=str(capture.OUT),
        reason='Worker-local initialization and outer request-span boundary; not an RCA intervention.'),indent=2)+'\n')
    capture.OUT = out
    capture.PROJECT = spec['name']
    capture.COMPOSE = ['docker-compose','-f',str(out/'compose.json')]
    capture.main()
    audit.OUT = out
    audit.main()


if __name__ == '__main__':
    main()
