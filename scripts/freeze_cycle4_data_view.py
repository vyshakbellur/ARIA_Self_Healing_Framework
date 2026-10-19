"""Freeze pre-repair agent evidence and offline boundary checks; no inference."""
import hashlib
import json
from pathlib import Path
from aria.investigation.journey_observation import build_journey_observation
from aria.investigation.pilot_library import build_source_library
from aria.investigation.trace_identity_query import TraceIdentityQuery


def main():
    root = Path(__file__).resolve().parents[1]
    capture = root / 'experiments/runs/cycle4-iteration8-data-journey-v1'
    out = root / 'experiments/runs/cycle4-iteration9-data-view-v1'
    if not json.loads((capture / 'independent-admission.json').read_text())['admitted']:
        raise ValueError('Capture not admitted')
    before = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in capture.iterdir() if p.is_file()}
    observation = build_journey_observation(capture)
    builds = json.loads((capture / 'source-builds.json').read_text())
    library = build_source_library(observation, builds, root / 'repos/otel-cycle3-git-backed')
    query = TraceIdentityQuery(observation)
    phases = json.loads((capture / 'phases.json').read_text())
    expected = {r['trace_id'] for p in phases[:2] for r in p['requests']}
    recovery = {r['trace_id'] for p in phases[2:] for r in p['requests']}
    actual = {r['trace_id'] for r in observation['requests']}
    counts = []
    for trace in sorted(actual):
        page = query.query(trace, offset=0)
        counts.append({'trace_id': trace, 'page_bytes': len(json.dumps(page).encode())})
    serialized = json.dumps(library._docs)
    checks = dict(requests_preserved=actual == expected, recovery_ids_excluded=all(t not in serialized for t in recovery),
        no_deployments_label='deployments' not in library._docs, build_provenance_present='build_provenance' in library._docs,
        capture_unchanged=before == {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in capture.iterdir() if p.is_file()})
    if not all(checks.values()):
        raise ValueError(checks)
    out.mkdir(exist_ok=False)
    for name, value in [('observation.json', observation), ('library.json', library._docs), ('catalog.json', library.catalog()),
                        ('checks.json', checks), ('query-pages.json', counts), ('capture-hashes.json', before)]:
        (out / name).write_text(json.dumps(value, indent=2) + '\n')
    for source in ('scripts/freeze_cycle4_data_view.py', 'aria/investigation/journey_observation.py',
                   'aria/investigation/pilot_library.py', 'aria/investigation/trace_identity_query.py'):
        (out / Path(source).name).write_bytes((root / source).read_bytes())
    print(json.dumps(dict(checks=checks, documents=len(library._docs), requests=len(actual),
        spans=len(observation['spans']), logs=len(observation['logs']), metrics=len(observation['metrics']),
        observation_bytes=len(json.dumps(observation).encode())), indent=2))


if __name__ == '__main__':
    main()
