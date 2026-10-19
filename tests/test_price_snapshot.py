import copy
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import pytest
from aria.investigation.price_snapshot import observation_packet, verify_source

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "experiments/runs/cycle2-iteration16-price-barrier-v1"

def fixture():
    if not (RUN / "phases.json").exists() or not (RUN / "fault-traces.jsonl").exists():
        pytest.skip("local-only historical price capture not installed")
    phases = json.loads((RUN / "phases.json").read_text())
    cutoff = datetime.fromisoformat(phases[1]["trace_available_at"])
    return phases, (RUN / "fault-traces.jsonl").read_bytes(), cutoff

def test_live_projection_and_oracle_isolation():
    phases, traces, cutoff = fixture()
    packet = observation_packet(phases, traces, cutoff=cutoff)
    changed = copy.deepcopy(phases)
    changed[0] = {"phase": "baseline", "oracle": "ANSWER"}
    changed[2] = {"phase": "recovery", "oracle": "ANSWER"}
    changed[1]["oracle"] = "ANSWER"
    for r in changed[1]["requests"]:
        r["cohort"] = "ANSWER"
    assert observation_packet(changed, traces, cutoff=cutoff) == packet
    obj = json.loads(packet)
    assert all(r["completeness"] == "partial" for r in obj["evidence"])
    assert sum(r["payload_kind"] == "http.response" for r in obj["evidence"]) == 6
    assert b"ANSWER" not in packet

def test_cutoff_and_missing_traces():
    phases, traces, cutoff = fixture()
    with pytest.raises(ValueError, match="after cutoff"):
        observation_packet(phases, traces, cutoff=datetime(2020, 1, 1, tzinfo=timezone.utc))
    with pytest.raises(ValueError, match="trace coverage"):
        observation_packet(phases, b"", cutoff=cutoff)
    with pytest.raises(ValueError, match="byte budget"):
        observation_packet(phases, traces, cutoff=cutoff, max_bytes=1)

def test_unrelated_trace_is_excluded():
    phases, traces, cutoff = fixture()
    unrelated = json.dumps({"resourceSpans": [{"scopeSpans": [{"spans": [
        {"traceId": "unrelated", "name": "ANSWER", "endTimeUnixNano": "9999999999999999999"}
    ]}]}]}).encode()
    assert observation_packet(phases, traces, cutoff=cutoff) == observation_packet(
        phases, traces + b"\n" + unrelated if not traces.endswith(b"\n") else traces + unrelated,
        cutoff=cutoff)

def test_source_image_binding():
    source = b"code"
    build = {"exit_code": 0, "image_inspect": {"Id": "image"}, "source_sha256": sha256(source).hexdigest()}
    assert verify_source([build], "image", source)["image"] == "image"
    for builds, image, raw in (([build], "other", source), ([build], "image", b"changed"), ([build, build], "image", source)):
        with pytest.raises(ValueError):
            verify_source(builds, image, raw)
