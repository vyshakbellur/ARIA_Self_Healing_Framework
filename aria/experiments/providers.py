"""Reproducible model-provider adapters for publication experiments."""

from __future__ import annotations

import json
import urllib.request

from aria.experiments.runner import GenerationResponse
from aria.experiments.spec import RESPONSE_JSON_SCHEMA, ModelSpec


def call_ollama_json(
    prompt: str,
    model_spec: ModelSpec,
    *,
    endpoint: str = "http://localhost:11434/api/generate",
    timeout_seconds: int = 300,
) -> GenerationResponse:
    """Call Ollama with every stochastic and budget parameter explicit."""
    if model_spec.provider != "ollama":
        raise ValueError("Ollama adapter requires provider='ollama'")
    payload = {
        "model": model_spec.model,
        "prompt": prompt,
        "stream": False,
        "format": RESPONSE_JSON_SCHEMA,
        "think": model_spec.think,
        "options": {
            "temperature": model_spec.temperature,
            "seed": model_spec.seed,
            "num_predict": model_spec.max_output_tokens,
            "top_p": model_spec.top_p,
            "top_k": model_spec.top_k,
            "num_ctx": model_spec.context_window,
        },
    }
    request = urllib.request.Request(
        endpoint,
        data=json.dumps(payload, separators=(",", ":")).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
        body = json.loads(response.read())
    if not body.get("done"):
        raise RuntimeError("Ollama returned an incomplete generation")
    if not isinstance(body.get("response"), str):
        raise RuntimeError("Ollama response has no text generation")

    def milliseconds(field: str) -> float | None:
        value = body.get(field)
        return round(value / 1_000_000, 3) if isinstance(value, int) else None

    return GenerationResponse(
        text=body["response"],
        prompt_tokens=body.get("prompt_eval_count"),
        output_tokens=body.get("eval_count"),
        total_duration_ms=milliseconds("total_duration"),
        load_duration_ms=milliseconds("load_duration"),
        done_reason=body.get("done_reason"),
    )
