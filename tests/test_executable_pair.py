import json
from hashlib import sha256

import pytest

from aria.investigation.executable_pair import execute


def test_same_symptom_distinct_origin_and_correct_repairs():
    upstream = execute("negative", "normal")
    downstream = execute("normal", "inverted")
    assert upstream["observation"]["response"] == downstream["observation"]["response"] == {"result": "rejected"}
    assert upstream["observation"]["producer_output"] != downstream["observation"]["producer_output"]
    assert not upstream["oracle"]["journey_recovered"]
    assert not downstream["oracle"]["journey_recovered"]
    # The appropriate component replaced with its known-good implementation.
    assert execute("normal", "normal")["oracle"]["journey_recovered"]
    # Replacing the already-correct component does not fix either faulty arm.
    assert not execute("negative", "normal")["oracle"]["journey_recovered"]
    assert not execute("normal", "inverted")["oracle"]["journey_recovered"]


def test_bypass_suppresses_error_but_violates_business_invariant():
    result = execute("negative", "bypass")
    assert result["observation"]["response"] == {"result": "accepted"}
    assert not result["oracle"]["business_invariant"]
    assert not result["oracle"]["journey_recovered"]


def test_packet_exact_executed_sources_and_no_oracle():
    result = execute(incident_id="opaque-17")
    packet = json.loads(result["packet"])
    assert packet["incident_id"] == "opaque-17"
    assert "oracle" not in packet
    assert b"journey_recovered" not in result["packet"]
    assert b"business_invariant" not in result["packet"]
    sources = {}
    for row in packet["evidence"]:
        payload = row["payload"].encode()
        assert sha256(payload).hexdigest() == row["source_sha256"]
        assert row["end_byte"] == len(payload)
        sources[row["source_uri"]] = row["payload"]
    combined = sources["snapshot:producer.py"] + sources["snapshot:validator.py"] + sources["snapshot:driver.py"]
    assert sha256(combined.encode()).hexdigest() == result["execution_sha256"]
    original = result["packet"]
    result["oracle"]["journey_recovered"] = False
    assert result["packet"] == original


def test_unknown_code_not_executed():
    with pytest.raises(ValueError):
        execute("arbitrary code")
