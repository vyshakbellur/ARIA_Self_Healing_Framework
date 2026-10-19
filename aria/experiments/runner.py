"""Strict single-case execution for paired context-fidelity treatments."""

from __future__ import annotations

import hashlib
import json
import random
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path

from aria.benchmark.manifest import CaseRecord
from aria.benchmark.metrics import evaluate_rca_prediction
from aria.experiments.context_treatments import (
    ContextTreatment,
    build_topology_context,
    graph_sha256,
)
from aria.experiments.prompting import build_prompt_artifact
from aria.experiments.spec import ExperimentSpec

RESULT_SCHEMA_VERSION = "aria.context-result/v2"
_KNOWN_INDICATOR_SUFFIXES = {
    "cpu",
    "mem",
    "memory",
    "disk",
    "delay",
    "loss",
    "socket",
    "error",
    "latency",
    "latency-50",
    "latency-90",
    "latency-99",
    "workload",
}
_KNOWN_FAULT_TYPES = {
    "cpu",
    "mem",
    "disk",
    "delay",
    "loss",
    "socket",
    "f1",
    "f2",
    "f3",
    "f4",
    "f5",
}


class PredictionParseError(ValueError):
    """The model response is not valid strict JSON."""


class PredictionSchemaError(ValueError):
    """The JSON response violates the frozen prediction schema."""


@dataclass(frozen=True)
class GenerationResponse:
    """Provider-neutral response text and measured generation metadata."""

    text: str
    prompt_tokens: int | None = None
    output_tokens: int | None = None
    total_duration_ms: float | None = None
    load_duration_ms: float | None = None
    done_reason: str | None = None


@dataclass(frozen=True)
class TreatmentResult:
    """One terminal, JSON-compatible experimental outcome."""

    schema_version: str
    experiment_sha256: str
    selection_sha256: str
    phase: str
    case_id: str
    case_metadata_sha256: str
    manifest_sha256: str
    topology_artifact_sha256: str
    graph_sha256: str
    treatment: str
    treatment_seed: int | None
    anchor_service: str | None
    execution_order: int
    treatment_order_seed: int
    prompt_sha256: str
    prompt_word_count: int
    prompt: str
    context_sha256: str
    telemetry_context_sha256: str
    telemetry_input_metric_count: int | None
    telemetry_retained_metric_count: int | None
    telemetry_excluded_metrics: tuple[str, ...]
    telemetry_excluded_metrics_sha256: str
    prompt_template_sha256: str
    response_schema_version: str
    response_schema_sha256: str
    provider: str
    model: str
    model_digest: str
    temperature: float
    generation_seed: int
    max_output_tokens: int
    top_p: float
    top_k: int
    context_window: int
    think: bool | None
    runtime_version: str
    status: str
    raw_predicted_service: str | None
    predicted_service: str | None
    service_label_adapter: str | None
    predicted_fault: str | None
    service_correct: bool
    fault_type_correct: bool
    joint_correct: bool
    latency_ms: float
    prompt_tokens: int | None
    output_tokens: int | None
    model_total_duration_ms: float | None
    model_load_duration_ms: float | None
    done_reason: str | None
    raw_response: str | None
    raw_response_sha256: str | None
    error: str | None

    def to_dict(self) -> dict[str, object]:
        value = asdict(self)
        value["telemetry_excluded_metrics"] = list(self.telemetry_excluded_metrics)
        return value


def _canonical_candidate(service: str, allowed_services: Sequence[str]) -> tuple[str, str]:
    normalized = service.strip().lower().replace("_", "").replace("-", "")
    matches = [
        candidate
        for candidate in allowed_services
        if candidate.lower().replace("_", "").replace("-", "") == normalized
    ]
    if len(matches) == 1:
        return matches[0], "exact"

    raw = service.strip().lower()
    metric_matches = []
    for candidate in allowed_services:
        prefix = f"{candidate.lower()}_"
        if raw.startswith(prefix) and raw[len(prefix) :] in _KNOWN_INDICATOR_SUFFIXES:
            metric_matches.append(candidate)
    if len(metric_matches) == 1:
        return metric_matches[0], "rcaeval_metric_suffix"

    train_ticket_matches = [
        candidate
        for candidate in allowed_services
        if candidate.startswith("ts-") and candidate[3:].lower() == raw
    ]
    if len(train_ticket_matches) == 1:
        return train_ticket_matches[0], "train_ticket_namespace"
    raise PredictionSchemaError(
        f"predicted service {service!r} is not one unambiguous graph service"
    )


def _parse_prediction(raw: str, allowed_services: Sequence[str]) -> tuple[str, str, str, str]:
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as error:
        raise PredictionParseError("response is not strict JSON") from error
    if not isinstance(value, dict):
        raise PredictionSchemaError("response JSON must be an object")
    required_keys = {"root_cause_service", "fault_type", "reasoning"}
    if set(value) != required_keys:
        raise PredictionSchemaError("response JSON must contain exactly the frozen schema keys")
    service = value.get("root_cause_service")
    fault = value.get("fault_type")
    if not isinstance(service, str) or not service.strip():
        raise PredictionSchemaError("root_cause_service must be a non-empty string")
    if not isinstance(fault, str) or not fault.strip():
        raise PredictionSchemaError("fault_type must be a non-empty string")
    if not isinstance(value.get("reasoning"), str) or not value["reasoning"].strip():
        raise PredictionSchemaError("reasoning must be a non-empty string")
    canonical, adapter = _canonical_candidate(service, allowed_services)
    canonical_fault = fault.strip().lower()
    if canonical_fault not in _KNOWN_FAULT_TYPES:
        raise PredictionSchemaError(f"fault_type {fault!r} is outside the frozen schema")
    return service, canonical, adapter, canonical_fault


def run_treatment(
    *,
    case: CaseRecord,
    experiment_spec: ExperimentSpec,
    telemetry_context: str,
    graph: Mapping[str, Mapping[str, object]],
    treatment: ContextTreatment | str,
    model_call: Callable[[str], str | GenerationResponse],
    execution_order: int = 0,
    anchor_service: str | None = None,
    telemetry_input_metric_count: int | None = None,
    telemetry_retained_metric_count: int | None = None,
    telemetry_excluded_metrics: Sequence[str] = (),
) -> TreatmentResult:
    """Execute one treatment and always return a terminal result row."""
    if case.case_id not in experiment_spec.selected_case_ids:
        raise ValueError(f"case {case.case_id!r} is outside the frozen selection")
    selected_treatment = ContextTreatment(treatment)
    if selected_treatment.value not in experiment_spec.treatments:
        raise ValueError(f"treatment {selected_treatment.value!r} is outside the experiment spec")
    expected_graph_sha256 = experiment_spec.graph_sha256(case.system)
    actual_graph_sha256 = graph_sha256(graph)
    if actual_graph_sha256 != expected_graph_sha256:
        raise ValueError("graph content does not match the experiment spec")
    model_spec = experiment_spec.model
    topology = build_topology_context(
        graph,
        selected_treatment,
        seed=experiment_spec.treatment_seed,
        anchor_service=anchor_service,
    )
    full_topology = build_topology_context(graph, ContextTreatment.FAITHFUL)
    if case.root_cause_service not in full_topology.nodes:
        raise ValueError(f"ground-truth service {case.root_cause_service!r} is absent from graph")
    prompt = build_prompt_artifact(
        case, experiment_spec.manifest_sha256, telemetry_context, topology
    )
    started = time.perf_counter()
    status = "success"
    raw_predicted_service = None
    predicted_service = None
    service_label_adapter = None
    predicted_fault = None
    raw = None
    prompt_tokens = None
    output_tokens = None
    model_total_duration_ms = None
    model_load_duration_ms = None
    done_reason = None
    error_message = None

    try:
        response = model_call(prompt.prompt)
        if isinstance(response, GenerationResponse):
            raw = response.text
            prompt_tokens = response.prompt_tokens
            output_tokens = response.output_tokens
            model_total_duration_ms = response.total_duration_ms
            model_load_duration_ms = response.load_duration_ms
            done_reason = response.done_reason
        else:
            raw = response
        if not isinstance(raw, str):
            raise PredictionSchemaError("model response must be text")
        (
            raw_predicted_service,
            predicted_service,
            service_label_adapter,
            predicted_fault,
        ) = _parse_prediction(raw, full_topology.nodes)
        if done_reason == "length":
            raise PredictionSchemaError("generation stopped at the output-token limit")
    except PredictionParseError as error:
        status = "parse_error"
        error_message = str(error)
    except PredictionSchemaError as error:
        status = "schema_error"
        error_message = str(error)
    except Exception as error:  # model SDK and transport failures are terminal rows
        status = "inference_error"
        error_message = f"{type(error).__name__}: {error}"

    latency_ms = round((time.perf_counter() - started) * 1000, 3)
    outcome = evaluate_rca_prediction(
        predicted_service if status == "success" else None,
        case.root_cause_service,
        predicted_fault if status == "success" else None,
        case.fault,
    )
    response_hash = hashlib.sha256(raw.encode("utf-8")).hexdigest() if raw is not None else None
    frozen_excluded_metrics = tuple(sorted(str(name) for name in telemetry_excluded_metrics))
    excluded_metrics_hash = hashlib.sha256(
        json.dumps(frozen_excluded_metrics, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return TreatmentResult(
        schema_version=RESULT_SCHEMA_VERSION,
        experiment_sha256=experiment_spec.experiment_sha256,
        selection_sha256=experiment_spec.selection_sha256,
        phase=experiment_spec.phase,
        case_id=case.case_id,
        case_metadata_sha256=case.metadata_sha256,
        manifest_sha256=experiment_spec.manifest_sha256,
        topology_artifact_sha256=experiment_spec.topology_artifact_sha256(case.system),
        graph_sha256=actual_graph_sha256,
        treatment=topology.treatment.value,
        treatment_seed=topology.seed,
        anchor_service=topology.anchor_service,
        execution_order=execution_order,
        treatment_order_seed=experiment_spec.treatment_order_seed,
        prompt_sha256=prompt.prompt_sha256,
        prompt_word_count=prompt.prompt_word_count,
        prompt=prompt.prompt,
        context_sha256=prompt.context_sha256,
        telemetry_context_sha256=hashlib.sha256(
            telemetry_context.strip().encode("utf-8")
        ).hexdigest(),
        telemetry_input_metric_count=telemetry_input_metric_count,
        telemetry_retained_metric_count=telemetry_retained_metric_count,
        telemetry_excluded_metrics=frozen_excluded_metrics,
        telemetry_excluded_metrics_sha256=excluded_metrics_hash,
        prompt_template_sha256=experiment_spec.prompt_template_sha256,
        response_schema_version=experiment_spec.response_schema_version,
        response_schema_sha256=experiment_spec.response_schema_sha256,
        provider=model_spec.provider,
        model=model_spec.model,
        model_digest=model_spec.model_digest,
        temperature=model_spec.temperature,
        generation_seed=model_spec.seed,
        max_output_tokens=model_spec.max_output_tokens,
        top_p=model_spec.top_p,
        top_k=model_spec.top_k,
        context_window=model_spec.context_window,
        think=model_spec.think,
        runtime_version=model_spec.runtime_version,
        status=status,
        raw_predicted_service=raw_predicted_service,
        predicted_service=predicted_service,
        service_label_adapter=service_label_adapter,
        predicted_fault=predicted_fault,
        service_correct=outcome.service_correct,
        fault_type_correct=outcome.fault_type_correct,
        joint_correct=outcome.joint_correct,
        latency_ms=latency_ms,
        prompt_tokens=prompt_tokens,
        output_tokens=output_tokens,
        model_total_duration_ms=model_total_duration_ms,
        model_load_duration_ms=model_load_duration_ms,
        done_reason=done_reason,
        raw_response=raw,
        raw_response_sha256=response_hash,
        error=error_message,
    )


def run_case_treatments(
    *,
    case: CaseRecord,
    experiment_spec: ExperimentSpec,
    telemetry_context: str,
    graph: Mapping[str, Mapping[str, object]],
    model_call: Callable[[str], str | GenerationResponse],
    anchor_service: str | None = None,
    telemetry_input_metric_count: int | None = None,
    telemetry_retained_metric_count: int | None = None,
    telemetry_excluded_metrics: Sequence[str] = (),
) -> tuple[TreatmentResult, ...]:
    """Run a preregistered ordered treatment set over one frozen case."""
    selected = tuple(ContextTreatment(treatment) for treatment in experiment_spec.treatments)
    if len(selected) != len(set(selected)):
        raise ValueError("treatments must be unique")
    if experiment_spec.treatment_order_scheme != "cyclic-latin-square-v1":
        raise ValueError("unsupported treatment order scheme")
    ordered = list(selected)
    random.Random(experiment_spec.treatment_order_seed).shuffle(ordered)
    case_rank = experiment_spec.selected_case_ids.index(case.case_id)
    rotation = case_rank % len(ordered)
    ordered = ordered[rotation:] + ordered[:rotation]
    return tuple(
        run_treatment(
            case=case,
            experiment_spec=experiment_spec,
            telemetry_context=telemetry_context,
            graph=graph,
            treatment=treatment,
            model_call=model_call,
            execution_order=execution_order,
            anchor_service=anchor_service,
            telemetry_input_metric_count=telemetry_input_metric_count,
            telemetry_retained_metric_count=telemetry_retained_metric_count,
            telemetry_excluded_metrics=telemetry_excluded_metrics,
        )
        for execution_order, treatment in enumerate(ordered)
    )


def write_results_jsonl(path: str | Path, results: Sequence[TreatmentResult]) -> None:
    """Persist canonical result rows and refuse accidental replacement."""
    destination = Path(path)
    with destination.open("x", encoding="utf-8") as output:
        for result in results:
            output.write(
                json.dumps(
                    result.to_dict(),
                    ensure_ascii=True,
                    allow_nan=False,
                    separators=(",", ":"),
                    sort_keys=True,
                )
            )
            output.write("\n")
