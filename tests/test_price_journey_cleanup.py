import io
import json
import subprocess

import pytest
from scripts import run_price_journey as runner


@pytest.mark.parametrize("restore_fails", [False, True])
def test_startup_failure_attempts_restoration(tmp_path, monkeypatch, restore_fails):
    lab = tmp_path / "lab"
    (lab / "flagd").mkdir(parents=True)
    (lab / "flagd/demo.flagd.json").write_text(json.dumps({"flags": {
        "productCatalogFailure": {"defaultVariant": "off", "variants": {"off": False}}
    }}))
    build = tmp_path / "experiments/runs/cycle2-iteration13-price-images-v1"
    build.mkdir(parents=True)
    (build / "builds.json").write_text(json.dumps([
        {"variant": v, "exit_code": 0, "image_inspect": {"Id": v}}
        for v in ("baseline", "mutant")]))
    out = tmp_path / "capture"
    monkeypatch.setattr(runner, "ROOT", tmp_path)
    monkeypatch.setattr(runner, "LAB", lab)
    monkeypatch.setattr("sys.argv", ["runner", "--output", str(out), "--trace-barrier"])
    monkeypatch.setattr(runner, "urlopen", lambda *a, **k: io.BytesIO(b'{"models": []}'))
    calls = []
    def run(command, **kwargs):
        calls.append(command)
        return subprocess.CompletedProcess(command, 1 if len(calls) == 1 or restore_fails else 0, b"", b"test failure")
    monkeypatch.setattr(runner.subprocess, "run", run)
    monkeypatch.setattr(runner.subprocess, "check_output", lambda command, **kwargs:
                        '[{"Image": "baseline"}]' if "inspect" in command else "catalog-id")
    runner.main()
    status = json.loads((out / "status.json").read_text())
    assert status["status"] == "incomplete"
    assert "CalledProcessError" in status["failure"]
    assert status["baseline_image_restored"] is (not restore_fails)
    assert len(calls) == 2
    assert calls[-1][-5:] == ["up", "-d", "--no-deps", "--no-build", "product-catalog"]
    assert calls[-1][-1] == "product-catalog"
    events = json.loads((out / "commands.json").read_text())
    assert any("restoration_error" in e for e in events) is restore_fails
