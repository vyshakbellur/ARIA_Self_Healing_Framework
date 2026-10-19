import json
import pytest
from scripts.run_external_pilot import expansion_jobs, verify_frozen_policy
from scripts.check_live_action_interface import sha


def test_predeclared_selection_and_parity():
    assert expansion_jobs() == [{"case": "case-003", "order": "source"},
                                {"case": "case-004", "order": "reversed"},
                                {"case": "case-005", "order": "source"},
                                {"case": "case-006", "order": "reversed"}]


def test_frozen_policy_enforcement(tmp_path):
    frozen = tmp_path / "frozen"; frozen.mkdir()
    current = tmp_path / "policy.py"; current.write_text("original")
    old = frozen / current.name; old.write_bytes(current.read_bytes())
    (frozen / "status.json").write_text(json.dumps({"artifact_hashes": {old.name: sha(old)}}))
    verify_frozen_policy(frozen, [current])
    current.write_text("changed")
    with pytest.raises(ValueError, match="frozen policy module changed"):
        verify_frozen_policy(frozen, [current])
