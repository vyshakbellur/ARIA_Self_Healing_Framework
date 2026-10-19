import json
import pytest
from pathlib import Path
from aria.investigation.compact_replay import compact, expand

def test_frozen_replay_roundtrip():
    path = Path(__file__).resolve().parents[1] / "experiments/runs/cycle2-iteration18-source-replay-v1/packet.json"
    if not path.exists():
        pytest.skip("local-only historical replay capture not installed")
    raw = path.read_bytes()
    result = compact(raw)
    assert expand(result) == json.loads(raw)
    assert len(result) < len(raw)

def test_empty_and_nonjson_payload():
    for rows in ([], [{"evidence_id": "e1", "payload": "plain text", "service": "a"}]):
        obj = {"observations": {"evidence": rows}}
        assert expand(compact(json.dumps(obj).encode())) == obj
