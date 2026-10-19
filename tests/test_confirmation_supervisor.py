import os
import sys

import pytest

from scripts.run_context_fidelity_confirmation import run_logged


def test_child_output_and_failure_are_preserved(tmp_path):
    log = tmp_path / "execution.log"
    result = run_logged(
        [sys.executable, "-c", "import sys; print('checkpoint', flush=True); print('failure', file=sys.stderr); sys.exit(7)"],
        repository=tmp_path, environment=dict(os.environ), log_path=log,
    )
    assert result.returncode == 7
    assert log.read_text().splitlines() == ["checkpoint", "failure"]


def test_log_is_never_overwritten(tmp_path):
    log = tmp_path / "execution.log"
    log.write_text("prior evidence")
    with pytest.raises(FileExistsError):
        run_logged([sys.executable, "-c", "pass"], repository=tmp_path,
                   environment=dict(os.environ), log_path=log)
    assert log.read_text() == "prior evidence"
