import json
import pytest
from aria.investigation.trace_capture import trace_services, complete_lines, wait_for_traces


def data(services):
    return (json.dumps({"resourceSpans": [{"resource": {"attributes": [
        {"key": "service.name", "value": {"stringValue": service}}]},
        "scopeSpans": [{"spans": [{"traceId": "request"}]}]} for service in services]}) + "\n").encode()


def test_partial_tail_not_evidence():
    raw = data(["frontend"]) + b'{"broken":'
    assert complete_lines(raw) == data(["frontend"])
    assert trace_services(raw) == {"request": {"frontend"}}


def test_delayed_delivery():
    tick = [0]
    def sleep(seconds): tick[0] += seconds
    def read(): return data(["frontend"] if tick[0] < 2 else ["frontend", "product-catalog"])
    raw, report = wait_for_traces(read, ["request"], seconds=3, clock=lambda: tick[0], wall=lambda: tick[0], sleep=sleep)
    assert report["complete"] and len(report["attempts"]) == 3
    assert "product-catalog" in trace_services(raw)["request"]


def test_timeout_does_not_promote_partial():
    tick = [0]
    def sleep(seconds): tick[0] += seconds
    _, report = wait_for_traces(lambda: data(["frontend"]), ["request"], seconds=2,
        clock=lambda: tick[0], wall=lambda: tick[0], sleep=sleep)
    assert not report["complete"]
    assert report["attempts"][-1]["missing_ids"] == ["request"]


def test_no_vacuous_success():
    with pytest.raises(ValueError):
        wait_for_traces(lambda: b"", [])
