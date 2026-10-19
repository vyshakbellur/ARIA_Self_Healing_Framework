import json
import shutil
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from aria.investigation.architecture_context import load_architecture_context
from aria.investigation.incident_packet import build_packet, validate_answer
from aria.investigation.replay import exercise
from scripts.run_incident_replay import ROOT, SCENARIOS, git, prepare_case


@pytest.fixture
def committed(tmp_path):
    repo = tmp_path / "repo"
    shutil.copytree(ROOT / "tests/fixtures/incident_app", repo)
    git(repo, "init")
    git(repo, "config", "user.name", "Test")
    git(repo, "config", "user.email", "test@example.invalid")
    git(repo, "add", ".")
    git(repo, "-c", "core.hooksPath=/dev/null", "commit", "-m", "baseline")
    return repo, git(repo, "rev-parse", "HEAD"), datetime.now(timezone.utc)


def load(repo, revision, now, **kwargs):
    return load_architecture_context(repo, revision, environment="local-replay",
                                     captured_at=now, as_of=now, **kwargs)


def test_architecture_is_supplied_and_revision_pinned(committed):
    repo, revision, now = committed
    (repo / "architecture.md").write_text("Uncommitted untrusted text")
    result = load(repo, revision, now)
    assert result["services"]["checkout"]["calls"] == ["pricing"]
    assert "Uncommitted" not in result["document"]["content"]
    assert result["interpretation"] == "declared_architecture_not_observed_request_path"
    assert {x["path"] for x in result["source"]} == {"checkout.py", "pricing.py"}


def test_architecture_limits_and_environment(committed):
    repo, revision, now = committed
    with pytest.raises(ValueError, match="budget"):
        load(repo, revision, now, max_chars=10)
    with pytest.raises(ValueError, match="environment"):
        load_architecture_context(repo, revision, environment="prod", captured_at=now, as_of=now)
    with pytest.raises(ValueError, match="unavailable"):
        load_architecture_context(repo, revision, environment="local-replay",
                                  captured_at=now + timedelta(seconds=1), as_of=now)
    with pytest.raises(ValueError, match="relative"):
        load(repo, revision, now, manifest_path="../outside")


def test_unknown_dependency_rejected(committed):
    repo, revision, now = committed
    manifest = json.loads((repo / "services.json").read_text())
    manifest["services"]["checkout"]["calls"] = ["nonexistent"]
    (repo / "services.json").write_text(json.dumps(manifest))
    git(repo, "add", ".")
    git(repo, "-c", "core.hooksPath=/dev/null", "commit", "-m", "map")
    with pytest.raises(ValueError, match="undeclared"):
        load(repo, git(repo, "rev-parse", "HEAD"), now)


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_actual_replay_controls_and_packet_barrier(tmp_path, scenario):
    jobs = prepare_case(tmp_path, *scenario)
    directory = tmp_path / scenario[0]
    observations = json.loads((directory / "observations.json").read_text())
    assert all(x["status"] == 200 for x in observations["before"]["requests"])
    requests = observations["during"]["requests"]
    failures = [x for x in requests if x["status"] >= 400]
    if scenario[1] == "code_regression":
        assert [(x["region"], x["client"]) for x in failures] == [("eu", "mobile")]
        recovered = json.loads((directory / "predesigned-rollback-observations.json").read_text())
        assert all(x["status"] == 200 for x in recovered["requests"])
    elif scenario[3]:
        assert len(failures) == 4
    else:
        assert not failures
    traces = observations["during"]["traces"]
    assert len(traces) == 8
    for request in requests:
        flow = {s["service"]: s for s in traces if s["trace_id"] == request["trace_id"]}
        assert flow["pricing"]["parent_span_id"] == flow["checkout"]["span_id"]
    low, full = jobs
    low_evidence = {e["id"]: e for e in low["packet"]["evidence"]}
    full_evidence = {e["id"]: e for e in full["packet"]["evidence"]}
    assert all(full_evidence[k] == v for k, v in low_evidence.items())
    assert scenario[1] not in full["prompt"]
    assert "causal_commit" not in full["prompt"]
    # Evaluator labels are not arguments to packet construction.
    full["truth"]["root_service"] = "tampered"
    rebuilt = build_packet(architecture=observations["architecture"], changes=observations["changes"],
                           before=observations["before"], during=observations["during"])
    assert rebuilt == full["packet"]


def test_answer_reference_validation():
    packet = {"service_inventory": ["pricing"], "evidence": [{"id": "E1", "kind": "logs"}]}
    answer = dict(root_service="pricing", suspected_commit=None, mechanism="hypothesis",
                  evidence_ids=["E1"], counterevidence="none known", next_check="inspect",
                  mitigation="propose", verification="retest", risks="unknown")
    validate_answer(answer, packet)
    with pytest.raises(ValueError, match="references"):
        validate_answer({**answer, "evidence_ids": ["E99"]}, packet)
    with pytest.raises(ValueError, match="commit"):
        validate_answer({**answer, "suspected_commit": "f" * 40}, packet)
    with pytest.raises(ValueError, match="root"):
        validate_answer({**answer, "root_service": "unknown"}, packet)


def test_invalid_repetitions_rejected():
    with pytest.raises(ValueError, match="positive"):
        exercise(Path("unused"), repetitions=0)


def test_checkout_directional_control_and_business_recovery(tmp_path):
    jobs = prepare_case(tmp_path, "case-05", "checkout_contract_regression", "checkout", False,
                        "checkout", repetitions=2)
    directory = tmp_path / "case-05"
    obs = json.loads((directory / "observations.json").read_text())
    recovered = json.loads((directory / "predesigned-rollback-observations.json").read_text())
    assert len(obs["during"]["requests"]) == 8
    assert all(r["status"] == 500 for r in obs["during"]["requests"])
    assert all(s["status"] == 200 for s in obs["during"]["traces"] if s["service"] == "pricing")
    assert all(r["body"] == {"total": 1250, "currency": "USD"} for r in recovered["requests"])
    assert jobs[1]["truth"]["root_service"] == "checkout"
    assert jobs[1]["truth"]["causal_commit"] == obs["changes"]["deployed_revision"]
    assert "checkout_contract_regression" not in jobs[1]["prompt"]
