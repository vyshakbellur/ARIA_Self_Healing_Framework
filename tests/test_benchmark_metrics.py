"""Regression tests for publication-facing RCA metric definitions."""

import json
from pathlib import Path

from aria.benchmark.metrics import evaluate_rca_prediction, evaluate_result_cases


def test_correct_service_and_wrong_fault_are_scored_separately():
    outcome = evaluate_rca_prediction("cart-service", "cart_service", "CPU", "MEM")
    assert outcome.service_correct is True
    assert outcome.fault_type_correct is False
    assert outcome.joint_correct is False


def test_wrong_service_and_correct_fault_is_not_localization_success():
    outcome = evaluate_rca_prediction("frontend", "cart-service", "MEM", "MEM")
    assert outcome.service_correct is False
    assert outcome.fault_type_correct is True
    assert outcome.joint_correct is False


def test_both_correct_produces_joint_success():
    outcome = evaluate_rca_prediction("ts-order-service", "ts_order_service", "LOSS", "loss")
    assert outcome.service_correct is True
    assert outcome.fault_type_correct is True
    assert outcome.joint_correct is True


def test_neither_correct_produces_no_success():
    outcome = evaluate_rca_prediction("frontend", "payment", "CPU", "LOSS")
    assert outcome.service_correct is False
    assert outcome.fault_type_correct is False
    assert outcome.joint_correct is False


def test_service_scoring_rejects_partial_name_matches():
    outcome = evaluate_rca_prediction("orders", "orders-db", "CPU", "CPU")
    assert outcome.service_correct is False
    assert outcome.fault_type_correct is True
    assert outcome.joint_correct is False


def test_historical_e3_run_has_expected_independent_metrics():
    fixture_path = Path(__file__).parent / "fixtures" / "historical_e3_metric_contingency.json"
    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
    cases = []
    for cell in fixture["contingency"]:
        predicted_service = "cart" if cell["service_correct"] else "checkout"
        predicted_fault = "CPU" if cell["fault_correct"] else "MEM"
        cases.extend(
            {
                "rca_llm_service": predicted_service,
                "ground_truth": "cart",
                "rca_llm_fault": predicted_fault,
                "fault_type": "CPU",
            }
            for _ in range(cell["count"])
        )

    metrics = evaluate_result_cases(cases)

    assert metrics == {
        "evaluated": 74,
        "service_correct": 60,
        "service_ac_at_1": 81.1,
        "fault_type_correct": 30,
        "fault_type_accuracy": 40.5,
        "joint_correct": 23,
        "joint_accuracy": 31.1,
    }
    assert metrics["evaluated"] == fixture["evaluated"]
