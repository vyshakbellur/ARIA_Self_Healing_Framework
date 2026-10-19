import json
import pytest
from scripts.price_test_gate import outcomes, PACKAGE, verify
from scripts.test_price_container import run_command
from pathlib import Path


def test_archived_results_pass():
    root = Path(__file__).resolve().parents[1]
    if not (root / "experiments/runs/cycle2-iteration12-price-unit-v2").exists():
        pytest.skip("local-only historical container test capture not installed")
    assert verify(root / "experiments/runs/cycle2-iteration12-price-unit-v2")["unit_mechanism_gate"] == "passed"


def test_duplicate_and_build_failure_rejected():
    row = json.dumps({"Package": PACKAGE, "Action": "pass", "Test": "test"})
    with pytest.raises(ValueError):
        outcomes(row + "\n" + row)
    with pytest.raises(ValueError):
        outcomes(json.dumps({"Action": "build-fail"}))


def test_incomplete_not_a_pass(tmp_path):
    (tmp_path / "baseline.jsonl").write_text("")
    with pytest.raises(ValueError):
        verify(tmp_path)


def test_container_name_cannot_be_archive_member():
    with pytest.raises(ValueError):
        run_command("run.sh", "image", b"true")
    command = run_command("aria-cycle2-price-test-13", "image", b"true")
    assert command[command.index("--name")+1] == "aria-cycle2-price-test-13"
