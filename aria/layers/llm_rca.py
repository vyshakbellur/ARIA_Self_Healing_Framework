"""
ARIA Layer 3+: LLM-Powered Root Cause Analysis

Uses a Large Language Model (Gemini, OpenAI, or Ollama) to analyze
telemetry anomalies + codebase context together for more accurate RCA.

The LLM receives:
  1. Telemetry anomaly signals (from Layer 2)
  2. Codebase knowledge graph (service dependencies, code structure)
  3. Source code context (when available from knowledge_graph.extractor)

Returns structured RCA with identified root cause service, fault type,
confidence score, and reasoning.
"""

import json
import os
import re
import time


# ─────────────────────────────────────────────────────────────────────────────
# Prompt Template
# ─────────────────────────────────────────────────────────────────────────────
RCA_PROMPT_TEMPLATE = """You are an expert Site Reliability Engineer performing root cause analysis on a microservice system.

## Telemetry Anomaly
The following services are showing anomalous behavior. For each service, you see the metric deltas between the baseline (healthy) and current (degraded) state:

{anomaly_context}

## System Architecture
Service dependency graph:
{dependency_context}

## Codebase Context
{code_context}

## Task
Identify the ROOT CAUSE service — the single service where the fault originated.

CRITICAL: Faults cascade through dependencies. The service showing the worst symptoms (highest latency, most errors) is often a DOWNSTREAM VICTIM, not the root cause. Instead, look for:

1. **CPU fault**: A service with a dramatic CPU increase (e.g., 5% → 90%) is likely the root cause
2. **MEM fault**: A service with sharp memory increase while others are stable
3. **DISK fault**: A service with disk I/O issues may show SUBTLE CPU increase while causing latency in services that depend on it. Look for the service whose CPU/memory changed FIRST or most fundamentally, even if the change appears small
4. **LOSS (packet loss)**: Network packet loss on one service causes latency spikes in ALL services that call it. The root cause has a small but consistent error rate increase. Look upstream — the service CAUSING errors, not the one RECEIVING them
5. **DELAY fault**: One service is artificially slow, causing cascading timeouts. The root cause service shows increased latency without increased CPU (it's waiting, not computing)

The root cause is almost always the service injected with the fault, which may show only moderate anomalies while its dependents show dramatic ones.

Respond with ONLY this JSON (no markdown, no explanation):
{{
  "root_cause_service": "<service-name>",
  "fault_type": "<CPU|MEM|DELAY|DISK|LOSS|NETWORK|AUTH|CONFIG>",
  "confidence": <0.0-1.0>,
  "reasoning": "<one sentence explaining why this service is the root cause>",
  "evidence": ["<metric1>", "<metric2>"]
}}"""


# ─────────────────────────────────────────────────────────────────────────────
# LLM Provider Abstraction
# ─────────────────────────────────────────────────────────────────────────────
def call_gemini(prompt: str, api_key: str = None,
                model: str = "gemini-2.0-flash") -> str:
    """Call Google Gemini API."""
    try:
        from google import genai
    except ImportError:
        raise ImportError(
            "google-genai not installed. Run: pip install google-genai")

    key = api_key or os.environ.get("GOOGLE_API_KEY")
    if not key:
        raise ValueError("No Gemini API key. Set GOOGLE_API_KEY or pass api_key=")

    client = genai.Client(api_key=key)
    response = client.models.generate_content(
        model=model,
        contents=prompt,
    )
    return response.text


def call_openai(prompt: str, api_key: str = None,
                model: str = "gpt-4o-mini") -> str:
    """Call OpenAI API."""
    try:
        import openai
    except ImportError:
        raise ImportError("openai not installed. Run: pip install openai")

    key = api_key or os.environ.get("OPENAI_API_KEY")
    client = openai.OpenAI(api_key=key)
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
        max_tokens=500,
    )
    return response.choices[0].message.content


def call_ollama(prompt: str, model: str = "llama3.2") -> str:
    """Call local Ollama instance."""
    import urllib.request
    payload = json.dumps({
        "model": model,
        "prompt": prompt,
        "stream": False,
    }).encode()
    req = urllib.request.Request(
        "http://localhost:11434/api/generate",
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read())["response"]


PROVIDERS = {
    "gemini": call_gemini,
    "openai": call_openai,
    "ollama": call_ollama,
}


# ─────────────────────────────────────────────────────────────────────────────
# Context Building
# ─────────────────────────────────────────────────────────────────────────────
def build_anomaly_context(baseline_snapshot: dict,
                          current_snapshot: dict) -> str:
    """Build a text description of metric deltas for the LLM.

    Shows ALL services with ANY metric change, so the LLM can
    distinguish root cause (subtle change) from victims (dramatic change).
    Skips metrics where data is unavailable (None).
    """
    lines = []
    for endpoint, curr in current_snapshot.items():
        if endpoint.startswith("_"):
            continue
        base = baseline_snapshot.get(endpoint, {})
        if not base:
            continue

        svc = curr.get("_service_name", endpoint)
        deltas = []

        # CPU delta — show even small changes
        cpu_b = base.get("_cpu_usage", 0)
        cpu_c = curr.get("_cpu_usage", 0)
        if cpu_b > 0 and abs(cpu_c - cpu_b) / max(cpu_b, 0.1) > 0.05:
            deltas.append(f"CPU: {cpu_b:.1f}% → {cpu_c:.1f}% "
                          f"(Δ{cpu_c - cpu_b:+.1f}%)")

        # Memory delta — show even small changes
        mem_b = base.get("_memory_usage", 0)
        mem_c = curr.get("_memory_usage", 0)
        if mem_b > 0 and abs(mem_c - mem_b) / max(mem_b, 1) > 0.05:
            deltas.append(f"MEM: {mem_b/1e6:.1f}MB → {mem_c/1e6:.1f}MB "
                          f"(Δ{(mem_c - mem_b)/1e6:+.1f}MB)")

        # Latency delta — skip if either side has no data
        lat_b = base.get("avg_time_ms")
        lat_c = curr.get("avg_time_ms")
        if lat_b is not None and lat_c is not None:
            if lat_b > 0 and abs(lat_c - lat_b) / max(lat_b, 0.1) > 0.1:
                deltas.append(f"Latency: {lat_b:.1f}ms → {lat_c:.1f}ms "
                              f"(Δ{lat_c - lat_b:+.1f}ms)")

        # Error rate delta
        err_b = base.get("_error_rate", 0)
        err_c = curr.get("_error_rate", 0)
        if abs(err_c - err_b) > 0.001:
            deltas.append(f"ErrorRate: {err_b:.4f} → {err_c:.4f}")

        # Workload delta — skip if either side has no data
        tpm_b = base.get("tpm")
        tpm_c = curr.get("tpm")
        if tpm_b is not None and tpm_c is not None:
            if tpm_b > 0 and abs(tpm_c - tpm_b) / max(tpm_b, 1) > 0.1:
                deltas.append(f"TPM: {tpm_b:.0f} → {tpm_c:.0f}")

        if deltas:
            lines.append(f"  {svc}: {', '.join(deltas)}")

    return "\n".join(lines) if lines else "  No significant metric changes detected."


def build_dependency_context(codebase_graph: dict) -> str:
    """Build a text description of service dependencies for the LLM.

    Supports two graph formats:
      1. Topology format: {svc: {calls: [...], role: ..., language: ...}}
      2. Legacy endpoint format: {endpoint: {service: ..., cb_instance: ...}}
    """
    lines = []
    seen = set()

    for key, graph in codebase_graph.items():
        svc = graph.get("service", key)

        # ── New topology format (has "calls" array) ──────────────────────
        if "calls" in graph:
            if svc in seen:
                continue
            seen.add(svc)
            calls = graph.get("calls", [])
            role = graph.get("role", "")
            lang = graph.get("language", "")
            if calls:
                call_str = ", ".join(calls)
                lines.append(f"  {svc} ({lang}) → [{call_str}]"
                             f"  // {role}")
            else:
                lines.append(f"  {svc} ({lang}) → [leaf, no downstream calls]"
                             f"  // {role}")
            continue

        # ── Legacy endpoint format ───────────────────────────────────────
        downstream = graph.get("cb_instance", graph.get("downstream_url", ""))
        dep_key = f"{svc}->{downstream}"
        if dep_key not in seen and svc != downstream:
            seen.add(dep_key)
            lines.append(f"  {svc} → {downstream} "
                         f"(timeout={graph.get('timeout_val', '?')})")

    return "\n".join(lines) if lines else "  No dependency information available."


def build_code_context(source_files: dict = None) -> str:
    """Build code context from extracted source files.

    Args:
        source_files: Dict of {filename: content} from knowledge_graph.extractor

    Returns:
        Formatted code context string for the LLM prompt.
    """
    if not source_files:
        return "  No source code context available."

    lines = []
    for filename, content in list(source_files.items())[:5]:  # limit to 5 files
        # Truncate each file to ~100 lines for prompt efficiency
        file_lines = content.split("\n")[:100]
        truncated = "\n".join(file_lines)
        lines.append(f"--- {filename} ---\n{truncated}")

    return "\n\n".join(lines)


# ─────────────────────────────────────────────────────────────────────────────
# Main LLM RCA Function
# ─────────────────────────────────────────────────────────────────────────────
def llm_analyze_root_cause(baseline_snapshot: dict,
                           current_snapshot: dict,
                           codebase_graph: dict,
                           provider: str = "gemini",
                           api_key: str = None,
                           model: str = None,
                           source_files: dict = None,
                           extra_context: str = None) -> dict:
    """Run LLM-powered root cause analysis.

    Args:
        baseline_snapshot: Known-good ARIA telemetry snapshot
        current_snapshot: Current (degraded) ARIA telemetry snapshot
        codebase_graph: Codebase knowledge graph dict
        provider: LLM provider ("gemini", "openai", "ollama")
        api_key: API key (or set via env var)
        model: Model name override
        source_files: Optional dict of {filename: content} for code context
        extra_context: Optional additional context (e.g., git changes)

    Returns:
        Dict with: root_cause_service, fault_type, confidence, reasoning,
        evidence, provider, model, latency_ms, raw_response.
    """
    # Build prompt
    anomaly_ctx = build_anomaly_context(baseline_snapshot, current_snapshot)
    dep_ctx = build_dependency_context(codebase_graph)
    code_ctx = build_code_context(source_files)

    prompt = RCA_PROMPT_TEMPLATE.format(
        anomaly_context=anomaly_ctx,
        dependency_context=dep_ctx,
        code_context=code_ctx,
    )

    # Append extra context (e.g., git change context for E5)
    if extra_context:
        prompt += "\n" + extra_context

    # Select provider and model
    call_fn = PROVIDERS.get(provider)
    if not call_fn:
        raise ValueError(f"Unknown provider: {provider}. "
                         f"Choose from: {list(PROVIDERS.keys())}")

    default_models = {
        "gemini": "gemini-2.0-flash",
        "openai": "gpt-4o-mini",
        "ollama": "llama3.2",
    }
    model = model or default_models.get(provider)

    # Call LLM
    t0 = time.time()
    kwargs = {"prompt": prompt}
    if provider in ("gemini", "openai"):
        kwargs["api_key"] = api_key
    if model:
        kwargs["model"] = model

    raw = call_fn(**kwargs)
    latency = (time.time() - t0) * 1000

    # Parse JSON response
    result = _parse_llm_response(raw)
    result["provider"] = provider
    result["model"] = model
    result["latency_ms"] = round(latency, 1)
    result["raw_response"] = raw
    result["prompt_tokens"] = len(prompt.split())

    return result


def _parse_llm_response(raw: str) -> dict:
    """Extract structured JSON from LLM response text."""
    # Try direct JSON parse
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass

    # Try to find JSON block in markdown
    json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', raw, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group(1))
        except json.JSONDecodeError:
            pass

    # Try to find bare JSON object
    brace_match = re.search(r'\{[^{}]*"root_cause_service"[^{}]*\}', raw,
                            re.DOTALL)
    if brace_match:
        try:
            return json.loads(brace_match.group())
        except json.JSONDecodeError:
            pass

    # Fallback: extract what we can
    return {
        "root_cause_service": "unknown",
        "fault_type": "UNKNOWN",
        "confidence": 0.0,
        "reasoning": f"Failed to parse LLM response: {raw[:200]}",
        "evidence": [],
    }


# ─────────────────────────────────────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    # Quick test: print the prompt template with sample data
    print("ARIA LLM RCA Engine")
    print("=" * 60)
    print(f"Supported providers: {list(PROVIDERS.keys())}")
    print(f"Prompt template: ~{len(RCA_PROMPT_TEMPLATE.split())} words")
    print()
    sample_prompt = RCA_PROMPT_TEMPLATE.format(
        anomaly_context="  ts-order-service: CPU: 2.1% → 96.7%",
        dependency_context="  TravelServiceImpl → orderService (timeout=3s)",
        code_context="  No source code context available.",
    )
    print("Sample prompt:")
    print("-" * 60)
    print(sample_prompt)
