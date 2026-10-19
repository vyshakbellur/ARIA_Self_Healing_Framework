"""Metric definitions for root-cause analysis experiments.

Localization and fault classification are separate tasks.  Keeping their
metrics separate prevents a correct fault label from masking an incorrect
root-cause service prediction.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import asdict, dataclass


def _normalize_service_name(value: object) -> str:
    """Normalize service-name separators while preserving legacy matching."""
    return str(value or "").lower().strip().replace("-", "").replace("_", "")


def service_matches(predicted: object, expected: object) -> bool:
    """Return whether two normalized canonical service labels are equal."""
    prediction = _normalize_service_name(predicted)
    ground_truth = _normalize_service_name(expected)
    if not prediction or not ground_truth:
        return False
    return prediction == ground_truth


def legacy_substring_service_matches(predicted: object, expected: object) -> bool:
    """Reproduce the pre-v3 permissive score for historical audits only."""
    prediction = _normalize_service_name(predicted)
    ground_truth = _normalize_service_name(expected)
    if not prediction or not ground_truth:
        return False
    return prediction in ground_truth or ground_truth in prediction


@dataclass(frozen=True)
class RCAOutcome:
    """Independent correctness indicators for one RCA prediction."""

    service_correct: bool
    fault_type_correct: bool
    joint_correct: bool


def evaluate_rca_prediction(
    predicted_service: object,
    expected_service: object,
    predicted_fault_type: object,
    expected_fault_type: object,
) -> RCAOutcome:
    """Evaluate service localization and fault classification independently."""
    service_correct = service_matches(predicted_service, expected_service)
    fault_type_correct = (
        bool(predicted_fault_type)
        and str(predicted_fault_type).upper() == str(expected_fault_type).upper()
    )
    return RCAOutcome(
        service_correct=service_correct,
        fault_type_correct=fault_type_correct,
        joint_correct=service_correct and fault_type_correct,
    )


def summarize_rca_outcomes(outcomes: Iterable[RCAOutcome]) -> dict:
    """Aggregate RCA outcomes with explicit counts, denominators, and rates."""
    materialized = list(outcomes)
    evaluated = len(materialized)
    service_correct = sum(outcome.service_correct for outcome in materialized)
    fault_type_correct = sum(outcome.fault_type_correct for outcome in materialized)
    joint_correct = sum(outcome.joint_correct for outcome in materialized)

    def percentage(count: int) -> float | None:
        if evaluated == 0:
            return None
        return round(count / evaluated * 100, 1)

    return {
        "evaluated": evaluated,
        "service_correct": service_correct,
        "service_ac_at_1": percentage(service_correct),
        "fault_type_correct": fault_type_correct,
        "fault_type_accuracy": percentage(fault_type_correct),
        "joint_correct": joint_correct,
        "joint_accuracy": percentage(joint_correct),
    }


def evaluate_result_cases(cases: Iterable[Mapping[str, object]]) -> dict:
    """Recompute E3 metrics from persisted per-case result records."""
    outcomes = []
    for case in cases:
        if "rca_llm_service" not in case:
            continue
        outcomes.append(
            evaluate_rca_prediction(
                predicted_service=case.get("rca_llm_service"),
                expected_service=case.get("ground_truth"),
                predicted_fault_type=case.get("rca_llm_fault"),
                expected_fault_type=case.get("fault_type"),
            )
        )
    return summarize_rca_outcomes(outcomes)


def outcome_dict(outcome: RCAOutcome) -> dict[str, bool]:
    """Return JSON-ready per-case metric fields."""
    return asdict(outcome)
