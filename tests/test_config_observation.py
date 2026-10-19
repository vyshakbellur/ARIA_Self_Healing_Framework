import json
import pytest
from aria.investigation.config_observation import build_config_observation


@pytest.fixture
def capture(tmp_path):
    phases = []
    for index,name in enumerate(('baseline','restart_control','fault')):
        start = f'2026-09-30T10:0{index}:00+00:00'
        end = f'2026-09-30T10:0{index}:30+00:00'
        runtime = dict(container_id=f'container{index}',hostname=f'host{index}',image_id='image',
                       started_at=start,service='frontend',project='aria-otel',currency_addr='endpoint')
        phases.append(dict(phase=name,start=start,end=end,requests=[dict(trace_id=f't{index}',at=start,
            currency='EUR',status=500,body='body',oracle='forbidden')],runtime_before={'frontend':runtime},
            config_commit='a'*40,database_before='prices',database_after='prices'))
        for signal in ('traces','logs','metrics'):
            (tmp_path/f'{name}-{signal}.jsonl').write_text('{}\n')
        (tmp_path/f'{name}-frontend-log-streams.json').write_text(json.dumps(dict(stdout='raw out',stderr='raw error',oracle='forbidden')))
    phases.append(dict(phase='recovery',secret='NEVER_EXPOSE'))
    (tmp_path/'phases.json').write_text(json.dumps(phases))
    return tmp_path


def test_projection_excludes_evaluator_and_future(capture):
    result = build_config_observation(capture)
    serialized = json.dumps(result)
    assert 'NEVER_EXPOSE' not in serialized and 'forbidden' not in serialized
    assert len(result['requests']) == 3 and len(result['runtime']) == 3
    assert result['requests'][0]['currency'] == 'EUR'
    assert result['application_log_streams'][0]['stderr'] == 'raw error'
    assert all(set(w) == {'start','end'} for w in result['windows'])


@pytest.mark.parametrize('change', ['duplicate','overlap','outside','missing','unordered'])
def test_bad_windows_or_requests(capture, change):
    path = capture/'phases.json'; phases=json.loads(path.read_text())
    if change == 'duplicate': phases[1]['requests'][0]['trace_id']='t0'
    elif change == 'overlap': phases[1]['start']=phases[0]['start']
    elif change == 'outside': phases[1]['requests'][0]['at']=phases[0]['start']
    elif change == 'missing': phases.pop(1)
    elif change == 'unordered': phases[0],phases[1]=phases[1],phases[0]
    path.write_text(json.dumps(phases))
    with pytest.raises(ValueError): build_config_observation(capture)


def test_bound_fails_without_truncation(capture):
    with pytest.raises(ValueError): build_config_observation(capture,max_bytes=1)
