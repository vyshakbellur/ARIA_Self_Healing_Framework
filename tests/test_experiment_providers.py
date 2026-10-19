import json

import pytest

from aria.experiments.providers import call_ollama_json
from aria.experiments.spec import RESPONSE_JSON_SCHEMA, ModelSpec

MODEL = ModelSpec(
    provider="ollama",
    model="test-model",
    model_digest="sha256:test",
    runtime_version="0.test",
    temperature=0.0,
    seed=42,
    max_output_tokens=128,
    top_p=0.9,
    top_k=40,
    context_window=8192,
    think=False,
)


class FakeHTTPResponse:
    def __init__(self, value):
        self.value = value

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self):
        return json.dumps(self.value).encode("utf-8")


def test_ollama_adapter_sends_frozen_options_and_records_usage(monkeypatch):
    captured = {}

    def fake_urlopen(request, timeout):
        captured["payload"] = json.loads(request.data)
        captured["timeout"] = timeout
        return FakeHTTPResponse(
            {
                "done": True,
                "response": '{"root_cause_service":"cart","fault_type":"cpu"}',
                "prompt_eval_count": 200,
                "eval_count": 20,
                "total_duration": 1_500_000_000,
                "load_duration": 100_000_000,
                "done_reason": "stop",
            }
        )

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    response = call_ollama_json("prompt", MODEL, timeout_seconds=12)

    assert captured["payload"] == {
        "model": "test-model",
        "prompt": "prompt",
        "stream": False,
        "format": RESPONSE_JSON_SCHEMA,
        "think": False,
        "options": {
            "temperature": 0.0,
            "seed": 42,
            "num_predict": 128,
            "top_p": 0.9,
            "top_k": 40,
            "num_ctx": 8192,
        },
    }
    assert captured["timeout"] == 12
    assert response.prompt_tokens == 200
    assert response.output_tokens == 20
    assert response.total_duration_ms == 1500.0
    assert response.load_duration_ms == 100.0
    assert response.done_reason == "stop"


def test_ollama_adapter_rejects_wrong_provider():
    wrong = ModelSpec(**{**MODEL.__dict__, "provider": "other"})
    with pytest.raises(ValueError, match="provider='ollama'"):
        call_ollama_json("prompt", wrong)


@pytest.mark.parametrize(
    "body",
    [
        {"done": False, "response": "{}"},
        {"done": True},
    ],
)
def test_ollama_adapter_rejects_incomplete_responses(monkeypatch, body):
    monkeypatch.setattr("urllib.request.urlopen", lambda request, timeout: FakeHTTPResponse(body))
    with pytest.raises(RuntimeError):
        call_ollama_json("prompt", MODEL)
