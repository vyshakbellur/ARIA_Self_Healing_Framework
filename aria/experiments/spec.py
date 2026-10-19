"""Content-addressed configuration for publication experiments."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path

from aria.experiments.context_treatments import ContextTreatment
from aria.experiments.prompting import PROMPT_SCHEMA_VERSION, PROMPT_TEMPLATE_SHA256

EXPERIMENT_SPEC_SCHEMA_VERSION = "aria.experiment-spec/v1"
RESPONSE_SCHEMA_VERSION = "aria.rca-response/v2"
RESPONSE_JSON_SCHEMA = {
    "type": "object",
    "properties": {
        "root_cause_service": {"type": "string", "minLength": 1},
        "fault_type": {
            "type": "string",
            "enum": [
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
            ],
        },
        "reasoning": {"type": "string", "minLength": 1, "maxLength": 300},
    },
    "required": ["root_cause_service", "fault_type", "reasoning"],
    "additionalProperties": False,
}


def _digest(value: object) -> str:
    encoded = json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


RESPONSE_SCHEMA_SHA256 = _digest(RESPONSE_JSON_SCHEMA)


def _require_sha256(name: str, value: str) -> None:
    if len(value) != 64 or any(character not in "0123456789abcdef" for character in value):
        raise ValueError(f"{name} must be a lowercase hexadecimal SHA-256 digest")


def publication_source_sha256(repository: str | Path) -> str:
    """Hash the publication harness, including uncommitted and untracked source."""
    root = Path(repository)
    paths = sorted(
        [*root.glob("aria/benchmark/*.py"), *root.glob("aria/experiments/*.py")]
        + [root / "pyproject.toml"]
    )
    if not paths or any(not path.is_file() for path in paths):
        raise ValueError("publication source snapshot is incomplete")
    entries = []
    for path in paths:
        entries.append(
            {
                "path": path.relative_to(root).as_posix(),
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            }
        )
    return _digest(entries)


@dataclass(frozen=True)
class ModelSpec:
    """Complete local model and decoding identity."""

    provider: str
    model: str
    model_digest: str
    runtime_version: str
    temperature: float
    seed: int
    max_output_tokens: int
    top_p: float
    top_k: int
    context_window: int
    think: bool | None


@dataclass(frozen=True)
class ExperimentSpec:
    """Frozen scientific choices shared by every result in one experiment."""

    schema_version: str
    experiment_id: str
    protocol_version: str
    phase: str
    manifest_sha256: str
    selection_sha256: str
    selected_case_ids: tuple[str, ...]
    selected_case_ids_sha256: str
    dataset_repository: str
    dataset_revision: str
    index_sha256: str
    rcaeval_version: str
    telemetry_pre_seconds: int
    telemetry_post_seconds: int
    telemetry_max_metrics: int
    telemetry_ranking_method: str
    telemetry_scale_policy_version: str
    prompt_schema_version: str
    prompt_template_sha256: str
    response_schema_version: str
    response_schema_sha256: str
    topology_artifact_sha256_by_system: tuple[tuple[str, str], ...]
    graph_sha256_by_system: tuple[tuple[str, str], ...]
    topology_normalization_sha256_by_system: tuple[tuple[str, str], ...]
    shuffle_algorithm_version: str
    treatment_seed: int
    treatments: tuple[str, ...]
    treatment_order_scheme: str
    treatment_order_seed: int
    one_hop_anchor_policy: str
    model: ModelSpec
    primary_outcome: str
    secondary_outcomes: tuple[str, ...]
    primary_comparisons: tuple[tuple[str, str], ...]
    cluster_key: str
    multiplicity_method: str
    bootstrap_iterations: int
    bootstrap_seed: int
    inferential_test: str
    aria_git_commit: str
    aria_source_sha256: str
    experiment_sha256: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)

    def topology_artifact_sha256(self, system: str) -> str:
        return dict(self.topology_artifact_sha256_by_system)[system]

    def graph_sha256(self, system: str) -> str:
        return dict(self.graph_sha256_by_system)[system]


def build_experiment_spec(
    *,
    experiment_id: str,
    protocol_version: str,
    phase: str,
    manifest_sha256: str,
    selection_sha256: str,
    selected_case_ids: Sequence[str],
    dataset_repository: str,
    dataset_revision: str,
    index_sha256: str,
    rcaeval_version: str,
    telemetry_pre_seconds: int,
    telemetry_post_seconds: int,
    telemetry_max_metrics: int,
    telemetry_ranking_method: str,
    telemetry_scale_policy_version: str,
    topology_artifact_sha256_by_system: Mapping[str, str],
    graph_sha256_by_system: Mapping[str, str],
    topology_normalization_sha256_by_system: Mapping[str, str],
    shuffle_algorithm_version: str,
    treatment_seed: int,
    treatments: Sequence[ContextTreatment | str],
    treatment_order_scheme: str,
    treatment_order_seed: int,
    one_hop_anchor_policy: str,
    model: ModelSpec,
    primary_outcome: str,
    secondary_outcomes: Sequence[str],
    primary_comparisons: Sequence[tuple[str, str]],
    cluster_key: str,
    multiplicity_method: str,
    bootstrap_iterations: int,
    bootstrap_seed: int,
    inferential_test: str,
    aria_git_commit: str,
    aria_source_sha256: str,
) -> ExperimentSpec:
    """Validate and hash every choice capable of changing an experimental result."""
    for name, value in {
        "manifest_sha256": manifest_sha256,
        "selection_sha256": selection_sha256,
        "index_sha256": index_sha256,
        "aria_source_sha256": aria_source_sha256,
    }.items():
        _require_sha256(name, value)
    for mapping_name, mapping in {
        "topology_artifact_sha256_by_system": topology_artifact_sha256_by_system,
        "graph_sha256_by_system": graph_sha256_by_system,
        "topology_normalization_sha256_by_system": topology_normalization_sha256_by_system,
    }.items():
        if not mapping:
            raise ValueError(f"{mapping_name} cannot be empty")
        for system, value in mapping.items():
            _require_sha256(f"{mapping_name}[{system}]", value)
    systems = set(topology_artifact_sha256_by_system)
    if (
        set(graph_sha256_by_system) != systems
        or set(topology_normalization_sha256_by_system) != systems
    ):
        raise ValueError("topology artifact, graph, and normalization systems must match")
    if phase not in {"pilot", "confirmatory"}:
        raise ValueError("phase must be 'pilot' or 'confirmatory'")
    if telemetry_pre_seconds <= 0 or telemetry_post_seconds <= 0 or telemetry_max_metrics <= 0:
        raise ValueError("telemetry windows and metric budget must be positive")
    if bootstrap_iterations < 1:
        raise ValueError("bootstrap_iterations must be positive")
    if treatment_order_scheme != "cyclic-latin-square-v1":
        raise ValueError("unsupported treatment order scheme")
    case_ids = tuple(sorted(str(case_id) for case_id in selected_case_ids))
    if not case_ids or len(case_ids) != len(set(case_ids)):
        raise ValueError("selected cases must be non-empty and unique")
    selected_treatments = tuple(ContextTreatment(value).value for value in treatments)
    if len(selected_treatments) != len(set(selected_treatments)):
        raise ValueError("treatments must be unique")
    comparison_treatments = {item for pair in primary_comparisons for item in pair}
    if not comparison_treatments <= set(selected_treatments):
        raise ValueError("primary comparisons must reference selected treatments")
    if model.max_output_tokens < 1 or model.context_window < 1:
        raise ValueError("model token budgets must be positive")
    if not 0 <= model.top_p <= 1 or model.top_k < 0:
        raise ValueError("invalid model sampling parameters")
    if model.provider == "ollama" and model.think is None:
        raise ValueError("Ollama thinking mode must be explicit")

    body = {
        "schema_version": EXPERIMENT_SPEC_SCHEMA_VERSION,
        "experiment_id": experiment_id,
        "protocol_version": protocol_version,
        "phase": phase,
        "manifest_sha256": manifest_sha256,
        "selection_sha256": selection_sha256,
        "selected_case_ids": case_ids,
        "selected_case_ids_sha256": _digest(list(case_ids)),
        "dataset_repository": dataset_repository,
        "dataset_revision": dataset_revision,
        "index_sha256": index_sha256,
        "rcaeval_version": rcaeval_version,
        "telemetry_pre_seconds": telemetry_pre_seconds,
        "telemetry_post_seconds": telemetry_post_seconds,
        "telemetry_max_metrics": telemetry_max_metrics,
        "telemetry_ranking_method": telemetry_ranking_method,
        "telemetry_scale_policy_version": telemetry_scale_policy_version,
        "prompt_schema_version": PROMPT_SCHEMA_VERSION,
        "prompt_template_sha256": PROMPT_TEMPLATE_SHA256,
        "response_schema_version": RESPONSE_SCHEMA_VERSION,
        "response_schema_sha256": RESPONSE_SCHEMA_SHA256,
        "topology_artifact_sha256_by_system": tuple(
            sorted(topology_artifact_sha256_by_system.items())
        ),
        "graph_sha256_by_system": tuple(sorted(graph_sha256_by_system.items())),
        "topology_normalization_sha256_by_system": tuple(
            sorted(topology_normalization_sha256_by_system.items())
        ),
        "shuffle_algorithm_version": shuffle_algorithm_version,
        "treatment_seed": treatment_seed,
        "treatments": selected_treatments,
        "treatment_order_scheme": treatment_order_scheme,
        "treatment_order_seed": treatment_order_seed,
        "one_hop_anchor_policy": one_hop_anchor_policy,
        "model": asdict(model),
        "primary_outcome": primary_outcome,
        "secondary_outcomes": tuple(secondary_outcomes),
        "primary_comparisons": tuple(tuple(pair) for pair in primary_comparisons),
        "cluster_key": cluster_key,
        "multiplicity_method": multiplicity_method,
        "bootstrap_iterations": bootstrap_iterations,
        "bootstrap_seed": bootstrap_seed,
        "inferential_test": inferential_test,
        "aria_git_commit": aria_git_commit,
        "aria_source_sha256": aria_source_sha256,
    }
    constructor = {**body, "model": model}
    return ExperimentSpec(**constructor, experiment_sha256=_digest(body))
