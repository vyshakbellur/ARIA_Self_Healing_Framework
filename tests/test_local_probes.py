import json
import pytest
from scripts.run_price_diagnosis import load_packet, ROOT
from aria.investigation.local_probes import jobs
from jsonschema import Draft202012Validator

def test_inventory_exact_source_and_no_cross_probe_data():
    if not (ROOT / "experiments/runs/cycle2-iteration18-source-replay-v1").exists():
        pytest.skip("local-only historical replay capture not installed")
    raw = load_packet()
    source = json.loads(raw)
    probes = jobs(raw)
    assert [j[0] for j in probes] == ["database", "responses", "source"]
    assert len(json.loads(probes[0][2])) == 1
    assert len(json.loads(probes[1][2])) == 6
    assert json.loads(probes[2][2])[0] == source["resources"][0]
    assert "10100" not in probes[0][1] and "100" not in probes[2][1]
    for _, _, _, schema in probes:
        Draft202012Validator.check_schema(schema)
