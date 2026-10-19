"""Treatment-blind prompt artifacts for the context-fidelity experiment."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

from aria.benchmark.manifest import CaseRecord
from aria.experiments.context_treatments import TopologyContext

PROMPT_SCHEMA_VERSION = "aria.context-prompt/v1"

_PROMPT_TEMPLATE = """You are diagnosing one microservice failure.

Use only the evidence below. Identify the single service where the fault originated. A
service with severe symptoms may be a downstream victim, so distinguish propagation
from origin when the evidence supports it. Do not invent service names or evidence.

## Telemetry evidence
{telemetry_context}

## Architecture context
{architecture_context}

Return exactly one JSON object with this schema:
{{"root_cause_service":"<service>",
 "fault_type":"<cpu|mem|disk|delay|loss|socket|f1|f2|f3|f4|f5>",
 "reasoning":"<brief evidence-grounded explanation>"}}
"""
PROMPT_TEMPLATE_SHA256 = hashlib.sha256(_PROMPT_TEMPLATE.encode("utf-8")).hexdigest()


def _text_sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class PromptArtifact:
    """A prompt and the provenance needed to compare treatments pairwise."""

    schema_version: str
    case_id: str
    case_metadata_sha256: str
    manifest_sha256: str
    treatment: str
    treatment_seed: int | None
    context_sha256: str
    prompt_sha256: str
    prompt_word_count: int
    prompt: str


def build_prompt_artifact(
    case: CaseRecord,
    manifest_sha256: str,
    telemetry_context: str,
    topology_context: TopologyContext,
) -> PromptArtifact:
    """Render a deterministic prompt without revealing the treatment label."""
    if len(manifest_sha256) != 64:
        raise ValueError("manifest_sha256 must be a SHA-256 digest")
    telemetry = telemetry_context.strip()
    if not telemetry:
        raise ValueError("telemetry context cannot be empty")
    architecture = topology_context.render()
    prompt = _PROMPT_TEMPLATE.format(
        telemetry_context=telemetry,
        architecture_context=architecture,
    )
    return PromptArtifact(
        schema_version=PROMPT_SCHEMA_VERSION,
        case_id=case.case_id,
        case_metadata_sha256=case.metadata_sha256,
        manifest_sha256=manifest_sha256,
        treatment=topology_context.treatment.value,
        treatment_seed=topology_context.seed,
        context_sha256=_text_sha256(architecture),
        prompt_sha256=_text_sha256(prompt),
        prompt_word_count=len(prompt.split()),
        prompt=prompt,
    )
