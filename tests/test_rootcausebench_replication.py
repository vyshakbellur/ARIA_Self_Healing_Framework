import pytest
from scripts.replicate_rootcausebench_baselines import classify, load_native, edge_cases, AUDIT


def test_input_oracle_routing():
    assert classify("datasets/rootcausebench/x/environment/data/context/commits.json") == ("x", "visible", "context/commits.json")
    assert classify("datasets/rootcausebench/x/environment/data/status_feed.json") == ("x", "visible", "status_feed.json")
    assert classify("datasets/rootcausebench/x/tests/ground_truth.json") == ("x", "evaluator", "ground_truth.json")
    for p in ("../x", "/datasets/rootcausebench/x/environment/data/a", "datasets/rootcausebench/x/environment/data/../../tests/a",
              "datasets/rootcausebench/x/instruction.md", "datasets/rootcausebench/x/solution/solve.sh", "README.md"):
        assert classify(p) is None


@pytest.mark.skipif(not AUDIT.exists(), reason="pinned external audit not acquired")
def test_native_grader_edge_contracts():
    module, _ = load_native(AUDIT, "datasets/rootcausebench/ai-agent-registration-missing/tests/test_outputs.py")
    rows = {r["name"]: r["result"] for r in edge_cases(module)}
    assert rows["full_culprit"]["binary_pass"]
    assert rows["ambiguous_prefix"]["binary_pass"]
    assert rows["full_decoy"]["metrics"]["fell_for_decoy"]
    assert not rows["short_decoy"]["metrics"]["fell_for_decoy"]
    assert rows["short_decoy"]["metrics"]["graded_reward"] == 0.5
    assert rows["none_literal"]["binary_pass"] and not rows["null_not_none"]["binary_pass"]
    assert not rows["invalid_schema_correct_commit"]["binary_pass"]
    assert rows["invalid_schema_correct_commit"]["metrics"]["graded_reward"] == 1.0
    assert rows["wrong_service_action_correct_commit"]["metrics"]["graded_reward"] == 1.0
