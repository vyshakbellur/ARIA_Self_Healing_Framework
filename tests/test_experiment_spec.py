from dataclasses import replace

import pytest

from aria.experiments.context_treatments import ContextTreatment
from aria.experiments.spec import ModelSpec, build_experiment_spec


def kwargs():
    model = ModelSpec(
        provider="ollama",
        model="model",
        model_digest="sha256:model",
        runtime_version="0.31.1",
        temperature=0.0,
        seed=1,
        max_output_tokens=128,
        top_p=0.9,
        top_k=40,
        context_window=8192,
        think=False,
    )
    return {
        "experiment_id": "test",
        "protocol_version": "0.2",
        "phase": "pilot",
        "manifest_sha256": "a" * 64,
        "selection_sha256": "b" * 64,
        "selected_case_ids": ["b", "a"],
        "dataset_repository": "phamquiluan/RCAEval",
        "dataset_revision": "revision",
        "index_sha256": "c" * 64,
        "rcaeval_version": "1.6.0",
        "telemetry_pre_seconds": 600,
        "telemetry_post_seconds": 600,
        "telemetry_max_metrics": 20,
        "telemetry_ranking_method": "absolute-robust-effect",
        "telemetry_scale_policy_version": "v2",
        "topology_artifact_sha256_by_system": {"tt": "d" * 64, "ob": "e" * 64},
        "graph_sha256_by_system": {"tt": "f" * 64, "ob": "0" * 64},
        "topology_normalization_sha256_by_system": {"tt": "1" * 64, "ob": "2" * 64},
        "shuffle_algorithm_version": "directed-swap-v2",
        "treatment_seed": 5,
        "treatments": [
            ContextTreatment.TELEMETRY_ONLY,
            ContextTreatment.LABELS_ONLY,
            ContextTreatment.FAITHFUL,
            ContextTreatment.SHUFFLED,
        ],
        "treatment_order_scheme": "cyclic-latin-square-v1",
        "treatment_order_seed": 7,
        "one_hop_anchor_policy": "not-used",
        "model": model,
        "primary_outcome": "service_correct",
        "secondary_outcomes": ["fault_type_correct", "joint_correct"],
        "primary_comparisons": [
            ("faithful", "labels_only"),
            ("faithful", "shuffled"),
        ],
        "cluster_key": "system-service",
        "multiplicity_method": "holm",
        "bootstrap_iterations": 10_000,
        "bootstrap_seed": 11,
        "inferential_test": "cluster-sign-flip-v1",
        "aria_git_commit": "commit",
        "aria_source_sha256": "3" * 64,
    }


def test_spec_hash_is_order_independent_but_changes_with_scientific_fields():
    values = kwargs()
    first = build_experiment_spec(**values)
    reordered = {
        **values,
        "selected_case_ids": list(reversed(values["selected_case_ids"])),
        "graph_sha256_by_system": dict(reversed(list(values["graph_sha256_by_system"].items()))),
    }
    assert build_experiment_spec(**reordered).experiment_sha256 == first.experiment_sha256

    changed = {**values, "telemetry_max_metrics": 21}
    assert build_experiment_spec(**changed).experiment_sha256 != first.experiment_sha256
    changed = {**values, "model": replace(values["model"], think=True)}
    assert build_experiment_spec(**changed).experiment_sha256 != first.experiment_sha256


def test_ollama_thinking_mode_must_be_explicit():
    values = kwargs()
    values["model"] = replace(values["model"], think=None)
    with pytest.raises(ValueError, match="thinking mode"):
        build_experiment_spec(**values)
