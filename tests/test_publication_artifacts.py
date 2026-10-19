import hashlib
import json
from pathlib import Path

from aria.experiments.context_treatments import graph_sha256

ROOT = Path(__file__).parents[1]


def digest(value):
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def test_manifest_and_split_artifacts_recompute_and_have_frozen_cardinalities():
    manifest = json.loads(
        (ROOT / "experiments/artifacts/rcaeval_manifest_afeacb11.json").read_text()
    )
    manifest_hash = manifest.pop("manifest_sha256")
    assert digest(manifest) == manifest_hash
    assert len(manifest["cases"]) == 735

    split = json.loads(
        (ROOT / "experiments/artifacts/context_fidelity_split_v1.json").read_text()
    )
    split_hash = split.pop("split_sha256")
    assert digest(split) == split_hash
    assert len(split["calibration_case_ids"]) == 60
    assert len(split["population_case_ids"]) == 428
    assert len(split["pilot_case_ids"]) == 28
    assert len(split["confirmatory_case_ids"]) == 400
    assert set(split["pilot_case_ids"]).isdisjoint(split["confirmatory_case_ids"])


def test_topology_artifacts_recompute_and_match_policy():
    policy = json.loads(
        (ROOT / "experiments/config/rcaeval_trace_topology_v1.json").read_text()
    )
    split = json.loads(
        (ROOT / "experiments/artifacts/context_fidelity_split_v1.json").read_text()
    )
    calibration_hashes = dict(split["calibration_sha256_by_system"])
    expected_counts = {"ob": (11, 7, 9), "tt": (68, 27, 55)}
    for system, (candidate_count, observed_count, edge_count) in expected_counts.items():
        topology = json.loads(
            (
                ROOT
                / f"experiments/artifacts/rcaeval_{system}_trace_topology_v2.json"
            ).read_text()
        )
        topology_hash = topology.pop("topology_sha256")
        assert digest(topology) == topology_hash
        assert topology["calibration_selection_sha256"] == calibration_hashes[system]
        assert topology["nodes"] == policy["systems"][system]["candidate_nodes"]
        assert len(topology["nodes"]) == candidate_count
        assert len(topology["trace_observed_nodes"]) == observed_count
        assert len(topology["edges"]) == edge_count
        assert topology["candidate_nodes_sha256"] == digest(topology["nodes"])
        assert all(
            edge["caller"] in topology["nodes"] and edge["callee"] in topology["nodes"]
            for edge in topology["edges"]
        )
        graph = {
            node: {
                "calls": [
                    edge["callee"] for edge in topology["edges"] if edge["caller"] == node
                ]
            }
            for node in topology["nodes"]
        }
        assert len(graph_sha256(graph)) == 64
