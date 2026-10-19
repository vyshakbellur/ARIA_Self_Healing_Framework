import hashlib
import pytest
from scripts.audit_rootcausebench_artifact import selected, verify_blob


@pytest.mark.parametrize("path", ["LICENSE", "README.md", "datasets/rootcausebench/x/tests/test_outputs.py",
                                  "datasets/rootcausebench/x/environment/Dockerfile", "datasets/rootcausebench/x/task.toml"])
def test_contract_selection(path):
    assert selected(path)


@pytest.mark.parametrize("path", ["/LICENSE", "../LICENSE", "datasets/rootcausebench/../instruction.md",
    "datasets/rootcausebench/x/tests/ground_truth.json", "datasets/rootcausebench/x/solution/solve.sh",
    "datasets/rootcausebench/x/environment/data/logs.json", "benchmark-results/rootcausebench/results.json"])
def test_oracles_data_and_unsafe_paths_excluded(path):
    assert not selected(path)


def test_blob_integrity_binds_size_and_contents():
    data = b"example"
    row = {"size": 7, "sha": hashlib.sha1(b"blob 7\0example").hexdigest()}
    verify_blob(data, row)
    with pytest.raises(ValueError):
        verify_blob(b"EXAMPLE", row)
    with pytest.raises(ValueError):
        verify_blob(data, {**row, "size": 8})
