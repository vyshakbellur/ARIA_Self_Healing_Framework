import pytest
from aria.investigation.deadline import DeadlineGate, guarded_fetch


def clocks(batch=720):
    now = [1000., 20.]
    return now, DeadlineGate(batch, 60, wall=lambda: now[0], monotonic=lambda: now[1])


def test_normal_response_and_next_call():
    now, gate = clocks(); stamp = gate.begin()
    now[0] += 5; now[1] += 5
    assert not gate.finish(stamp)["late"]
    assert gate.begin()["timeout"] == 60


@pytest.mark.parametrize("clock", [0, 1])
def test_single_clock_jump_closes_gate(clock):
    now, gate = clocks(); stamp = gate.begin()
    now[clock] += 950
    assert gate.finish(stamp)["late"]
    with pytest.raises(RuntimeError): gate.begin()


@pytest.mark.parametrize("clock", [0, 1])
def test_clock_backwards_fails_closed(clock):
    now, gate = clocks(); stamp = gate.begin()
    now[clock] -= 1
    with pytest.raises(RuntimeError): gate.finish(stamp)
    with pytest.raises(RuntimeError): gate.begin()


def test_remaining_batch_limits_timeout_and_completion():
    now, gate = clocks(70)
    now[0] += 50; now[1] += 50
    stamp = gate.begin(); assert stamp["timeout"] == 20
    now[0] += 21; now[1] += 21
    assert gate.finish(stamp)["late"]


def test_batch_expired_without_starting_call():
    now, gate = clocks(); now[0] += 720
    with pytest.raises(RuntimeError, match="batch_deadline"): gate.begin()


def test_overlap_and_stamp_rejected():
    _, gate = clocks(); stamp = gate.begin()
    with pytest.raises(RuntimeError, match="already active"): gate.begin()
    with pytest.raises(RuntimeError, match="stamp mismatch"): gate.finish({})
    assert not gate.finish(stamp)["late"]


def test_late_raw_retained_and_no_followup():
    now, gate = clocks(); stamp = gate.begin(); record = {}
    def fetch(timeout):
        assert timeout == 60
        now[0] += 950; now[1] += 6
        return {"message": "preserve me"}
    with pytest.raises(RuntimeError, match="late response"):
        guarded_fetch(gate, stamp, fetch, record)
    assert record["raw"]["message"] == "preserve me" and record["timing"]["late"]
    with pytest.raises(RuntimeError): gate.begin()


def test_transport_error_closes_gate():
    _, gate = clocks(); stamp = gate.begin(); record = {}
    def fetch(timeout): raise TimeoutError("network timeout")
    with pytest.raises(TimeoutError): guarded_fetch(gate, stamp, fetch, record)
    assert "TimeoutError" in record["error"]
    with pytest.raises(RuntimeError): gate.begin()


def test_suspend_while_persisting_request_prevents_send():
    now, gate = clocks(); stamp = gate.begin(); now[0] += 900
    def fetch(timeout): pytest.fail("must not send after preparation delay")
    with pytest.raises(RuntimeError, match="pre_send_deadline"):
        guarded_fetch(gate, stamp, fetch, {})


def test_preparation_reduces_socket_timeout():
    now, gate = clocks(); stamp = gate.begin(); now[0] += 10; now[1] += 10
    assert gate.before_fetch(stamp) == 50


@pytest.mark.parametrize("value", [0, -1, float('inf'), float('nan')])
def test_bad_budget_rejected(value):
    with pytest.raises(ValueError): DeadlineGate(batch_seconds=value)
