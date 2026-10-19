import json
import pytest
from aria.investigation.journey_observation import build_journey_observation, nanos


def fixture(tmp_path):
    phases = []
    for index, phase in enumerate(('baseline', 'fault')):
        start, end = f'2026-09-30T00:0{index}:00+00:00', f'2026-09-30T00:0{index}:30+00:00'
        runtime = dict(container_id='c', hostname='h', image_id='i', started_at=start)
        phases.append(dict(phase=phase, start=start, end=end, runtime_before=runtime,
            database_before='observed', database_after='observed', requests=[dict(trace_id=phase, product='p',
                at=start, status=200, body='actual', expected='SECRET')]))
        span = dict(traceId=phase, spanId='s', name='operation', startTimeUnixNano=str(nanos(start)), endTimeUnixNano=str(nanos(end)))
        attrs = dict(attributes=[dict(key='host.name', value=dict(stringValue='h'))])
        trace = {'resourceSpans': [dict(resource=attrs, scopeSpans=[dict(spans=[span, dict(span, traceId='recovery')])])]}
        (tmp_path / f'{phase}-traces.jsonl').write_text(json.dumps(trace) + '\n')
        (tmp_path / f'{phase}-logs.jsonl').write_text('{}\n')
        (tmp_path / f'{phase}-metrics.jsonl').write_text('{}\n')
    phases.append(dict(phase='recovery', secret='SECRET'))
    (tmp_path / 'phases.json').write_text(json.dumps(phases))
    return phases


def test_excludes_future_and_evaluator_without_recovery_files(tmp_path):
    fixture(tmp_path)
    result = build_journey_observation(tmp_path)
    assert len(result['requests']) == len(result['spans']) == 2
    assert 'SECRET' not in json.dumps(result)
    assert 'expected' not in result['requests'][0]


def test_unknown_status_not_invented(tmp_path):
    phases = fixture(tmp_path)
    del phases[0]['requests'][0]['status']
    (tmp_path / 'phases.json').write_text(json.dumps(phases))
    assert 'status' not in build_journey_observation(tmp_path)['requests'][0]


@pytest.mark.parametrize('kind', ['overlap', 'duplicate', 'timezone'])
def test_reject_invalid_windows_requests(tmp_path, kind):
    phases = fixture(tmp_path)
    if kind == 'overlap':
        phases[1]['start'] = phases[0]['start']
    elif kind == 'duplicate':
        phases[1]['requests'][0]['trace_id'] = phases[0]['requests'][0]['trace_id']
    else:
        phases[0]['start'] = '2026-09-30T00:00:00'
    (tmp_path / 'phases.json').write_text(json.dumps(phases))
    with pytest.raises(ValueError):
        build_journey_observation(tmp_path)


def test_bound_fails_not_truncates(tmp_path):
    fixture(tmp_path)
    with pytest.raises(ValueError, match='no silent truncation'):
        build_journey_observation(tmp_path, max_bytes=20)


def test_source_hash_mismatch_rejected(monkeypatch, tmp_path):
    from aria.investigation.pilot_library import build_source_library
    monkeypatch.setattr('subprocess.check_output', lambda *a, **k: 'wrong source')
    builds = [dict(revision='a' * 40, image_inspect={'Id': 'image'}, source_hashes={'main.go': 'wrong'})]
    with pytest.raises(ValueError, match='Source does not match'):
        build_source_library({'limitations': []}, builds, tmp_path)


def test_ambiguous_builds_remain_candidates(monkeypatch, tmp_path):
    from aria.investigation.pilot_library import build_source_library
    monkeypatch.setattr('subprocess.check_output', lambda *a, **k: 'source')
    builds = [dict(revision=c * 40, image_inspect={'Id': 'same-image'}, source_hashes={}) for c in ('a', 'b')]
    library = build_source_library({'limitations': []}, builds, tmp_path)
    assert len(json.loads('\n'.join(library._docs['build_provenance']))) == 2
    assert 'deployments' not in library._docs
