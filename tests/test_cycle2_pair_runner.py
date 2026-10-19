import io
import json
from hashlib import sha256

import pytest
from scripts import run_cycle2_pair as runner


def test_failed_smoke_retained_and_stops(monkeypatch, tmp_path):
    out = tmp_path / "run"
    monkeypatch.setattr("sys.argv", ["run", "--output", str(out)])
    count = []
    def transport(request, **kwargs):
        if isinstance(request, str):
            return io.BytesIO(json.dumps({"models": [{"name": runner.MODEL, "digest": "test"}]}).encode())
        count.append(request)
        raise TimeoutError("test failure")
    monkeypatch.setattr(runner, "urlopen", transport)
    runner.main()
    assert len(count) == 1
    status = json.loads((out / "status.json").read_text())
    assert status["status"] == "incomplete"
    assert len(status["scores"]) == 2
    assert not any(s["completed"] for s in status["scores"])
    assert json.loads((out / "prediction-freeze.json").read_text())["sha256"] == sha256((out / "predictions.json").read_bytes()).hexdigest()


def test_frozen_packets_verify_hashes(tmp_path):
    for case in ("case-a", "case-b"):
        (tmp_path / f"{case}.json").write_bytes(b"{}")
    (tmp_path / "spec.json").write_text(json.dumps({"hashes": {
        f"{case}.json": sha256(b"{}").hexdigest() for case in ("case-a", "case-b")}}))
    assert len(runner.frozen_packets(tmp_path)) == 2
    (tmp_path / "case-a.json").write_bytes(b"changed")
    with pytest.raises(ValueError, match="hash mismatch"):
        runner.frozen_packets(tmp_path)


def test_only_declared_sentence_differs():
    assert runner.NEUTRAL == runner.ORIGINAL.replace(
        "Distinguish producer origin from validator detection.",
        "Distinguish the component violating the requirement from components merely detecting or propagating its effects.")


def test_wire_only_changes_property_order():
    body = {"model": runner.MODEL, "messages": [{"role": "user", "content": "same"}],
            "format": runner.CLAIM_SCHEMA, "options": runner.OPTIONS}
    original = runner.request_wire(body)
    ordered = runner.request_wire(body, ordered=True)
    assert original == json.dumps(body, sort_keys=True).encode()
    assert json.loads(original) == json.loads(ordered)
    fields = list(json.loads(ordered)["format"]["properties"])
    assert fields[:4] == list(runner.CLAIM_FIELDS)
    assert fields.index("origin") == 4
    assert list(json.loads(original)["format"]["properties"]) == sorted(fields)


@pytest.mark.parametrize("size", [False, True])
def test_success_freezes_before_oracle_read(monkeypatch, tmp_path, size):
    from pathlib import Path
    out = tmp_path / "success"
    argv = ["run", "--output", str(out)]
    if size:
        frozen = tmp_path / "frozen"
        frozen.mkdir()
        hashes = {}
        for case in ("case-a", "case-b"):
            packet = runner.execute(incident_id=case)["packet"]
            (frozen / f"{case}.json").write_bytes(packet)
            hashes[f"{case}.json"] = sha256(packet).hexdigest()
        (frozen / "spec.json").write_text(json.dumps({"hashes": hashes}))
        argv += ["--size", "--compare-frozen", str(frozen)]
    monkeypatch.setattr("sys.argv", argv)
    requested_models = []
    original_read = Path.read_text
    def checked_read(path, *args, **kwargs):
        if path == out / "oracle.json":
            assert (out / "prediction-freeze.json").exists()
        return original_read(path, *args, **kwargs)
    monkeypatch.setattr(Path, "read_text", checked_read)
    def transport(request, **kwargs):
        if isinstance(request, str):
            data = {"models": [{"name": model, "digest": "test"} for model in (runner.MODEL, "gemma3:12b")]}
        else:
            body = json.loads(request.data)
            requested_models.append(body["model"])
            answer = {"ok": True} if "ok" in body["format"]["properties"] else {
                "origin": "unknown", "evidence_ids": [], "explanation": "insufficient"}
            if "observed_quantity" in body["format"]["properties"]:
                answer.update(observed_quantity=2, validator_accepted=True,
                    producer_matches_requested_quantity=True, validator_decision_matches_positive_quantity_rule=True)
            data = {"model": body["model"], "done": True, "done_reason": "stop",
                    "prompt_eval_count": 100, "message": {"content": json.dumps(answer)}}
        return io.BytesIO(json.dumps(data).encode())
    monkeypatch.setattr(runner, "urlopen", transport)
    runner.main()
    assert json.loads((out / "status.json").read_text())["calls"] == (8 if size else 4)
    if size:
        assert requested_models == [runner.MODEL]*2 + ["gemma3:12b"]*2 + [runner.MODEL, "gemma3:12b", "gemma3:12b", runner.MODEL]
