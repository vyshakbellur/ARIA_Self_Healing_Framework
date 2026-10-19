from dataclasses import replace

import pytest

from aria.experiments.analysis import compare_paired_treatments, holm_adjust
from aria.experiments.runner import TreatmentResult

BASE = TreatmentResult(
    schema_version="aria.context-result/v2",
    experiment_sha256="0" * 64,
    selection_sha256="1" * 64,
    phase="pilot",
    case_id="case-0",
    case_metadata_sha256="a" * 64,
    manifest_sha256="b" * 64,
    topology_artifact_sha256="2" * 64,
    graph_sha256="3" * 64,
    treatment="faithful",
    treatment_seed=None,
    anchor_service=None,
    execution_order=0,
    treatment_order_seed=0,
    prompt_sha256="c" * 64,
    prompt_word_count=10,
    prompt="prompt",
    context_sha256="d" * 64,
    telemetry_context_sha256="4" * 64,
    telemetry_input_metric_count=10,
    telemetry_retained_metric_count=9,
    telemetry_excluded_metrics=("external_cpu",),
    telemetry_excluded_metrics_sha256="6" * 64,
    prompt_template_sha256="5" * 64,
    response_schema_version="aria.rca-response/v2",
    response_schema_sha256="7" * 64,
    provider="mock",
    model="model",
    model_digest="sha256:model",
    temperature=0.0,
    generation_seed=1,
    max_output_tokens=100,
    top_p=0.9,
    top_k=40,
    context_window=8192,
    think=False,
    runtime_version="test",
    status="success",
    raw_predicted_service="service",
    predicted_service="service",
    service_label_adapter="exact",
    predicted_fault="cpu",
    service_correct=True,
    fault_type_correct=True,
    joint_correct=True,
    latency_ms=1.0,
    prompt_tokens=10,
    output_tokens=5,
    model_total_duration_ms=1.0,
    model_load_duration_ms=0.0,
    done_reason="stop",
    raw_response="{}",
    raw_response_sha256="e" * 64,
    error=None,
)


def result(case_id, treatment, correct):
    return replace(
        BASE,
        case_id=case_id,
        treatment=treatment,
        service_correct=correct,
        joint_correct=correct,
    )


def test_paired_comparison_reports_discordance_effect_and_exact_test():
    rows = [
        result("a", "faithful", True),
        result("a", "shuffled", True),
        result("b", "faithful", True),
        result("b", "shuffled", False),
        result("c", "faithful", True),
        result("c", "shuffled", False),
        result("d", "faithful", False),
        result("d", "shuffled", True),
        result("e", "faithful", False),
        result("e", "shuffled", False),
    ]
    comparison = compare_paired_treatments(
        rows,
        reference_treatment="faithful",
        comparator_treatment="shuffled",
        cluster_by_case={case: case for case in "abcde"},
        bootstrap_iterations=500,
        bootstrap_seed=9,
    )

    assert comparison.pairs == 5
    assert comparison.both_correct == 1
    assert comparison.reference_only == 2
    assert comparison.comparator_only == 1
    assert comparison.neither_correct == 1
    assert comparison.reference_accuracy == 0.6
    assert comparison.comparator_accuracy == 0.4
    assert comparison.difference_percentage_points == 20.0
    assert comparison.mcnemar_exact_pvalue == 1.0
    assert 0 <= comparison.cluster_sign_flip_pvalue <= 1
    assert comparison.estimand == "case-weighted accuracy difference"
    assert comparison.ci_low_percentage_points <= 20 <= comparison.ci_high_percentage_points


def test_cluster_bootstrap_is_deterministic():
    rows = [
        result("a", "faithful", True),
        result("a", "labels_only", False),
        result("b", "faithful", False),
        result("b", "labels_only", True),
    ]
    kwargs = dict(
        reference_treatment="faithful",
        comparator_treatment="labels_only",
        cluster_by_case={"a": "service-1", "b": "service-2"},
        bootstrap_iterations=100,
        bootstrap_seed=3,
    )
    assert compare_paired_treatments(rows, **kwargs) == compare_paired_treatments(rows, **kwargs)


def test_paired_comparison_rejects_missing_pairs_and_identity_mismatch():
    with pytest.raises(ValueError, match="same non-empty case set"):
        compare_paired_treatments(
            [result("a", "faithful", True), result("b", "labels_only", False)],
            reference_treatment="faithful",
            comparator_treatment="labels_only",
            cluster_by_case={"a": "x", "b": "x"},
        )

    mismatched = replace(result("a", "labels_only", False), experiment_sha256="f" * 64)
    with pytest.raises(ValueError, match="share one experiment"):
        compare_paired_treatments(
            [result("a", "faithful", True), mismatched],
            reference_treatment="faithful",
            comparator_treatment="labels_only",
            cluster_by_case={"a": "x"},
        )


def test_holm_adjustment_is_monotone_and_preserves_keys():
    adjusted = holm_adjust({"a": 0.01, "b": 0.04, "c": 0.03})
    assert adjusted == {"a": 0.03, "b": 0.06, "c": 0.06}


def test_holm_rejects_invalid_probability():
    with pytest.raises(ValueError, match="lie in"):
        holm_adjust({"bad": 1.1})
