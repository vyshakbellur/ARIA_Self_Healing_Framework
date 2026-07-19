"""
ARIA Layer 3: Root Cause Analysis

Maps anomaly signals to probable root causes using the codebase knowledge graph.
Examines circuit breaker state, HTTP error codes, certificate warnings,
and traffic patterns to rank candidate root causes by probability.
"""


def analyze_root_cause(anomaly: dict, snapshot: dict,
                       codebase_graph: dict) -> dict:
    """Map anomaly signals to probable root causes using the codebase graph.

    Args:
        anomaly: Detected anomaly dict from Layer 2
        snapshot: Full current telemetry snapshot
        codebase_graph: Codebase knowledge graph for the active system

    Returns:
        RCA result dict with: endpoint, controller, service, feign_client,
        downstream_url, root_causes (ranked list), graph.
    """
    endpoint = anomaly["endpoint"]
    signals = anomaly["signals"]
    graph = codebase_graph.get(endpoint, {})
    cb_state = snapshot.get("_circuit_breaker", {})
    cert_warnings = snapshot.get("_cert_warnings", [])

    candidates = []

    # Check circuit breaker state
    cb = graph.get("cb_instance")
    if cb and cb_state.get(cb) == "OPEN":
        candidates.append({
            "rank": 1, "probability": 0.92,
            "cause": f"Circuit breaker '{cb}' is in OPEN state",
            "evidence": f"CB metrics show OPEN state for instance '{cb}'",
            "category": "circuit_breaker",
        })

    # Check for 504/503 → timeout
    curr_statuses = anomaly["current_data"].get("statuses", {})
    if "504" in curr_statuses or "503" in curr_statuses:
        timeout_prob = 0.78
        if cb_state.get(cb) == "OPEN":
            timeout_prob = 0.45
        candidates.append({
            "rank": 2, "probability": timeout_prob,
            "cause": (f"Downstream {graph.get('downstream_url', 'service')} "
                      f"responding above timeout threshold"),
            "evidence": (f"avgTime {anomaly['current_data']['avg_time_ms']}ms "
                         f"exceeds configured timeout {graph.get('timeout_val', '?')}"),
            "category": "timeout",
        })

    # Check for auth failures
    if "401" in curr_statuses or "403" in curr_statuses:
        candidates.append({
            "rank": 1, "probability": 0.88,
            "cause": (f"Authentication failure on downstream "
                      f"{graph.get('downstream_url', 'service')}"),
            "evidence": (f"HTTP 401/403 — OAuth token expired or RBAC policy "
                         f"mismatch in {graph.get('auth_class', 'SecurityConfig')}"),
            "category": "auth_failure",
        })

    # Check for certificate warnings
    if cert_warnings:
        for cert in cert_warnings:
            candidates.append({
                "rank": 1, "probability": 0.95,
                "cause": (f"Certificate '{cert['alias']}' expires in "
                          f"{cert['expiry_days']} days"),
                "evidence": f"Trust store: {cert['store']}",
                "category": "certificate",
            })

    # Traffic spike/drop
    if "traffic_volume_anomaly" in signals:
        vol_sig = signals["traffic_volume_anomaly"]
        if vol_sig["direction"] == "drop" and vol_sig["ratio"] == 0.0:
            candidates.append({
                "rank": 1, "probability": 0.91,
                "cause": (f"Feature flag may be disabled for "
                          f"endpoint '{endpoint}'"),
                "evidence": ("TPM dropped to 0 — check feature flag "
                             "state for this endpoint"),
                "category": "config_drift",
            })
        elif vol_sig["direction"] == "spike":
            candidates.append({
                "rank": 1, "probability": 0.75,
                "cause": (f"Unexpected traffic surge — "
                          f"{vol_sig['ratio']}× normal volume"),
                "evidence": (f"Current TPM: {vol_sig['current_tpm']}, "
                             f"baseline: {vol_sig['baseline_tpm']}"),
                "category": "traffic_spike",
            })

    # Deduplicate and sort by probability
    seen = set()
    unique = []
    for c in sorted(candidates, key=lambda x: -x["probability"]):
        if c["category"] not in seen:
            seen.add(c["category"])
            unique.append(c)

    return {
        "endpoint":       endpoint,
        "controller":     graph.get("controller", "Unknown"),
        "service":        graph.get("service", "Unknown"),
        "feign_client":   graph.get("feign_client", "Unknown"),
        "downstream_url": graph.get("downstream_url", "Unknown"),
        "root_causes":    unique[:3],
        "graph":          graph,
    }
