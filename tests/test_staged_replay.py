import json
import pytest
from scripts.run_price_diagnosis import load_packet, ROOT
from aria.investigation.staged_replay import select, with_claims

def test_equal_raw_evidence_and_unedited_wrong_claims():
    if not (ROOT / "experiments/runs/cycle2-iteration18-source-replay-v1").exists():
        pytest.skip("local-only historical replay capture not installed")
    original = json.loads(load_packet())
    raw = select(load_packet())
    selected = json.loads(raw)
    assert selected["resources"] == original["resources"]
    assert len(selected["observations"]["evidence"]) == 8
    assert selected["observations"]["evidence"] == [r for r in original["observations"]["evidence"] if r["payload_kind"] != "otel.span"]
    claims = [{"arm": a, "answer": {"deliberately_wrong": "UNCHANGED"}} for a in ("database", "responses", "source")]
    staged = json.loads(with_claims(raw, claims))
    extracted = staged.pop("intermediate_model_claims")
    assert staged == selected
    assert all(r["unverified_model_output"] == {"deliberately_wrong": "UNCHANGED"} for r in extracted)
    assert extracted[2]["parent_ids"] == ["s1"]
    with pytest.raises(ValueError):
        with_claims(raw, claims[:2])
