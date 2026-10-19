"""End-to-end execution helpers for frozen context-fidelity experiments."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path

from aria.benchmark.manifest import CaseRecord
from aria.benchmark.rcaeval_io import read_case_telemetry, split_metrics_at_injection
from aria.experiments.runner import GenerationResponse, TreatmentResult, run_case_treatments
from aria.experiments.spec import ExperimentSpec
from aria.experiments.telemetry_context import build_metric_context, filter_metric_frame


def case_record_from_dict(value: Mapping[str, object]) -> CaseRecord:
    """Rehydrate a case only after its canonical metadata digest is verified."""
    normalized = dict(value)
    normalized["modalities"] = tuple(normalized["modalities"])
    expected_hash = str(normalized.pop("metadata_sha256"))
    encoded = json.dumps(
        normalized, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode("utf-8")
    if hashlib.sha256(encoded).hexdigest() != expected_hash:
        raise ValueError("case metadata hash mismatch")
    return CaseRecord(**normalized, metadata_sha256=expected_hash)


def graph_from_topology_artifact(value: Mapping[str, object]) -> dict[str, dict[str, list[str]]]:
    nodes = tuple(str(node) for node in value["nodes"])
    edges = value["edges"]
    return {
        node: {
            "calls": [
                str(edge["callee"])
                for edge in edges
                if str(edge["caller"]) == node
            ]
        }
        for node in nodes
    }


def execute_cases(
    *,
    experiment_spec: ExperimentSpec,
    cases: Sequence[CaseRecord],
    data_root: str | Path,
    graphs: Mapping[str, Mapping[str, Mapping[str, object]]],
    model_call: Callable[[str], str | GenerationResponse],
    completed_case_ids: frozenset[str] = frozenset(),
    on_case_complete: Callable[[str, tuple[TreatmentResult, ...]], None] | None = None,
) -> tuple[TreatmentResult, ...]:
    """Execute complete paired treatment blocks with frozen telemetry settings.

    Completed case IDs support crash-safe resumption. A case is skipped only
    after the caller has validated a durable checkpoint containing its complete
    treatment block.
    """
    indexed = {case.case_id: case for case in cases}
    if set(indexed) != set(experiment_spec.selected_case_ids):
        raise ValueError("case records do not exactly match the experiment selection")
    unknown_completed = completed_case_ids - set(experiment_spec.selected_case_ids)
    if unknown_completed:
        raise ValueError(f"completed cases are outside the frozen selection: {sorted(unknown_completed)}")
    results = []
    for case_id in experiment_spec.selected_case_ids:
        if case_id in completed_case_ids:
            continue
        case = indexed[case_id]
        telemetry = read_case_telemetry(Path(data_root) / case.case_id, case)
        graph = graphs[case.system]
        allowed_services = frozenset(graph)
        metrics, excluded = filter_metric_frame(telemetry.metrics, allowed_services)
        before, after = split_metrics_at_injection(
            metrics,
            case.inject_time,
            pre_seconds=experiment_spec.telemetry_pre_seconds,
            post_seconds=experiment_spec.telemetry_post_seconds,
        )
        context = build_metric_context(
            before, after, max_metrics=experiment_spec.telemetry_max_metrics
        )
        case_results = run_case_treatments(
                case=case,
                experiment_spec=experiment_spec,
                telemetry_context=context,
                graph=graph,
                model_call=model_call,
                telemetry_input_metric_count=len(telemetry.metrics.columns) - 1,
                telemetry_retained_metric_count=len(metrics.columns) - 1,
                telemetry_excluded_metrics=excluded,
            )
        results.extend(case_results)
        if on_case_complete is not None:
            on_case_complete(case_id, case_results)
    expected = (len(cases) - len(completed_case_ids)) * len(experiment_spec.treatments)
    if len(results) != expected:
        raise RuntimeError(f"incomplete result matrix: got {len(results)}, expected {expected}")
    return tuple(results)
