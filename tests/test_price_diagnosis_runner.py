import io
import json
from hashlib import sha256
import pytest
from scripts import run_price_diagnosis as runner

@pytest.mark.parametrize("fail_smoke", [False, True])
def test_runner_freezes_and_stops_without_retry(tmp_path, monkeypatch, fail_smoke):
    folder = tmp_path / "experiments/runs/cycle2-iteration18-source-replay-v1"
    folder.mkdir(parents=True)
    raw = b'{"fixture":true}'
    (folder / "packet.json").write_bytes(raw)
    (folder / "audit.json").write_text(json.dumps({"packet_sha256": sha256(raw).hexdigest()}))
    monkeypatch.setattr(runner, "ROOT", tmp_path)
    monkeypatch.setattr("sys.argv", ["runner"])
    sent = []
    def fetch(req, **kwargs):
        if isinstance(req, str):
            data = {"models": []} if req.endswith("/ps") else {"models": [{"name": runner.MODEL, "digest": "test"}]}
        else:
            body = json.loads(req.data)
            sent.append(body)
            if len(sent) <= 2:
                answer = {"ok": not fail_smoke}
            else:
                answer = {k: "unknown" for k in ("origin", "mechanism", "alternative", "mitigation", "unknowns")}
                answer["evidence_ids"] = []
            data = dict(model=runner.MODEL, done=True, done_reason="stop", prompt_eval_count=10,
                        message={"content": json.dumps(answer)})
        return io.BytesIO(json.dumps(data).encode())
    monkeypatch.setattr(runner, "urlopen", fetch)
    runner.main()
    out = tmp_path / "experiments/runs/cycle2-iteration19-price-diagnosis-v1"
    status = json.loads((out / "status.json").read_text())
    assert len(sent) == (1 if fail_smoke else 4)
    assert status["completed_diagnoses"] == (0 if fail_smoke else 2)
    assert bool(status["failure"]) is fail_smoke
    assert sha256((out / "predictions.json").read_bytes()).hexdigest() == json.loads((out / "freeze.json").read_text())["predictions_sha256"]
    if not fail_smoke:
        assert sent[2]["messages"][1] == sent[3]["messages"][1]
