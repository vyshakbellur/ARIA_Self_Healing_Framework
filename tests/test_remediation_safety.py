import pytest

from aria.cli import SCENARIOS, run_scenario
from aria.layers.remediation import apply_safe_fixes


@pytest.mark.parametrize("scenario", SCENARIOS)
@pytest.mark.parametrize("system", ["portfolio", "trainticket"])
def test_demo_suggestions_never_authorize_automatic_changes(scenario, system):
    result = run_scenario(scenario, system)
    for remediation in result["remediations"]:
        assert remediation["safe_count"] == 0
        for action in remediation["actions"]:
            assert action["tier"] == "REVIEW-REQUIRED"
            assert action["auto_apply"] is False
            assert "accommodates observed p95" not in action["rationale"]
            assert "within SLA bounds" not in action["risk"]


def test_legacy_writer_cannot_mutate_ambiguous_yaml_or_backup(tmp_path):
    config = tmp_path / "application.yml"
    before = "a:\n  timeout: 3s\nb:\n  timeout: 3s\n"
    config.write_text(before)
    backup = tmp_path / "application.yml.aria_backup"
    backup.write_text("previous backup")
    actions = [{"endpoint": "/x", "actions": [{
        "tier": "SAFE", "auto_apply": True, "change_key": "b.timeout",
        "current_val": "3s", "new_val": "5s", "action": "change timeout",
    }]}]
    with pytest.raises(RuntimeError, match="disabled"):
        apply_safe_fixes(actions, str(config))
    assert config.read_text() == before
    assert backup.read_text() == "previous backup"


def test_legacy_writer_rejects_even_without_existing_target(tmp_path):
    target = tmp_path / "missing.yml"
    with pytest.raises(RuntimeError, match="disabled"):
        apply_safe_fixes([], str(target))
    assert not target.exists()
