import pytest
from aria.investigation.pilot_library import PilotLibrary
from aria.investigation.trace_identity_query import TraceIdentityQuery
from scripts.cycle3_agent_pilot import make_payload, dispatch_tool, validate_payload


def test_equal_schema_and_final_no_tools():
    payload = make_payload([], structured=True)
    validate_payload(payload)
    assert {t['name'] for t in payload['tools']} == {'retrieve', 'trace_identity'}
    assert 'tools' not in make_payload([], final=True, structured=True)
    for tool in payload['tools']:
        assert set(tool['parameters']['required']) == set(tool['parameters']['properties'])
        assert tool['parameters']['additionalProperties'] is False


def test_dispatch_preserves_raw_access_and_no_evaluator_access():
    library = PilotLibrary({'observed': 'raw'})
    query = TraceIdentityQuery({'spans': [], 'runtime': []})
    assert dispatch_tool('retrieve', dict(operation='read', document='observed', start_line=1, needle=''), library)['lines'][0]['text'] == 'raw'
    assert dispatch_tool('trace_identity', dict(trace_id='missing', offset=0), library, query)['total_matches'] == 0
    for name, args in [('shell', {}), ('trace_identity', dict(trace_id='x', offset=0, max_bytes=9000)), ('retrieve', dict(operation='read', document='../checks.json', start_line=1, needle=''))]:
        with pytest.raises(ValueError):
            dispatch_tool(name, args, library, query)


def test_old_mode_cannot_use_new_tool():
    with pytest.raises(ValueError):
        dispatch_tool('trace_identity', dict(trace_id='t', offset=0), PilotLibrary({}))
