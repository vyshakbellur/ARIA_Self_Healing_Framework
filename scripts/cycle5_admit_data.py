"""Independent admission plus pre-repair observation freeze; no model calls."""
import hashlib
import json
from pathlib import Path
from scripts.audit_cycle4_data_capture import audit
from aria.investigation.journey_observation import build_journey_observation

ROOT=Path(__file__).resolve().parents[1]
CAPTURE=ROOT/'experiments/runs/cycle5-iteration10-data-journey-v1'
OUT=ROOT/'experiments/runs/cycle5-iteration10-data-view-v1'


def main():
    if OUT.exists(): raise FileExistsError(OUT)
    result=audit(CAPTURE)
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in CAPTURE.iterdir() if p.is_file()}
    # Preserve a failed independent gate as well as a successful one.
    OUT.mkdir()
    (OUT/'independent-admission.json').write_text(json.dumps(result,indent=2)+'\n')
    (OUT/'capture-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
    for source in (Path(__file__),ROOT/'scripts/audit_cycle4_data_capture.py',ROOT/'aria/investigation/journey_observation.py'):
        (OUT/source.name).write_bytes(source.read_bytes())
    if not result['admitted']: raise ValueError('Independent capture admission failed')
    observation=build_journey_observation(CAPTURE)
    phases=json.loads((CAPTURE/'phases.json').read_text())
    recovery={r['trace_id'] for p in phases if p['phase']=='recovery' for r in p['requests']}
    expected={r['trace_id'] for p in phases if p['phase'] in ('baseline','fault') for r in p['requests']}
    serialized=json.dumps(observation,indent=2)
    checks=dict(requests_preserved={r['trace_id'] for r in observation['requests']}==expected,
                recovery_ids_absent=all(r not in serialized for r in recovery),
                raw_capture_unchanged=hashes=={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in CAPTURE.iterdir() if p.is_file()})
    (OUT/'checks.json').write_text(json.dumps(checks,indent=2)+'\n')
    if not all(checks.values()): raise ValueError('Pre-repair boundary failure')
    (OUT/'observation.json').write_text(serialized+'\n')
    print(json.dumps(dict(admitted=True,requests=len(observation['requests']),spans=len(observation['spans']),
        logs=len(observation['logs']),metrics=len(observation['metrics']),checks=checks)))


if __name__=='__main__': main()
