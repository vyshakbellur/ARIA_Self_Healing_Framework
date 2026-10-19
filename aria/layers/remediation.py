"""
ARIA Layer 4: Risk-Tiered Remediation Engine

Generates heuristic suggestions, not verified repairs. All require review.
The deprecated generic YAML writer fails closed: config-only is not safe by default.
"""



def generate_remediation(rca: dict, anomaly: dict, snapshot: dict,
                         system: str = "portfolio") -> dict:
    """Generate tiered remediation suggestions based on RCA results.

    Args:
        rca: RCA result from Layer 3
        anomaly: Detected anomaly from Layer 2
        snapshot: Full current telemetry snapshot
        system: Active system name (for path generation)

    Returns:
        Dict with: endpoint, rca, actions (list), safe_count, review_count.
    """
    graph = rca["graph"]
    causes = rca["root_causes"]
    endpoint = rca["endpoint"]
    curr_data = anomaly["current_data"]

    actions = []

    for cause in causes:
        cat = cause["category"]

        if cat == "circuit_breaker":
            actions.append({
                "tier": "REVIEW-REQUIRED",
                "action": "Increase circuit breaker waitDurationInOpenState",
                "file": "src/main/resources/application.yml",
                "change_key": graph.get("cb_wait_key"),
                "current_val": graph.get("cb_wait_val"),
                "new_val": "60s",
                "rationale": (f"CB is OPEN; extending wait duration prevents "
                              f"rapid re-open cycling while downstream recovers."),
                "risk": "UNKNOWN — verify downstream recovery and retry policy",
                "rollback": ("Revert waitDurationInOpenState to previous "
                             "value and restart pod"),
                "auto_apply": False,
            })

        elif cat == "timeout":
            new_timeout = ("6s" if curr_data["avg_time_ms"] > 5000
                           else "5s")
            actions.append({
                "tier": "REVIEW-REQUIRED",
                "action": (f"Increase timeout from "
                           f"{graph.get('timeout_val', '3s')} to {new_timeout}"),
                "file": "src/main/resources/application.yml",
                "change_key": graph.get("timeout_key"),
                "current_val": graph.get("timeout_val"),
                "new_val": new_timeout,
                "rationale": (
                    f"avgTime is {curr_data['avg_time_ms']}ms — current "
                    f"timeout is {graph.get('timeout_val', '3s')}. "
                    "Mean latency alone does not establish the cause, tail "
                    "latency or a safe timeout. Inspect downstream health, "
                    "latency distribution and request deadlines before changing it."
                ),
                "risk": "UNKNOWN — validate SLA, deadlines and resource occupancy",
                "rollback": "Revert timeoutDuration, restart pods",
                "auto_apply": False,
            })

        elif cat == "auth_failure":
            pkg = ("trainticket" if system == "trainticket"
                   else "portfolioexp")
            actions.append({
                "tier": "REVIEW-REQUIRED",
                "action": (f"Validate OAuth token configuration in "
                           f"{graph.get('auth_class', 'SecurityConfig')}"),
                "file": (f"src/main/java/com/firm/{pkg}/config/"
                         f"{graph.get('auth_class', 'SecurityConfig')}.java"),
                "change_key": "oauth2.client.credentials.token-uri",
                "current_val": "Check ADFS endpoint configuration",
                "new_val": "Renew client credentials or rotate secret",
                "rationale": ("HTTP 401/403 responses indicate token expiry "
                              "or RBAC misconfiguration post-deployment."),
                "risk": "MEDIUM — requires credential rotation coordination",
                "rollback": "Revert security config to previous version",
                "auto_apply": False,
            })

        elif cat == "certificate":
            cert_info = snapshot.get("_cert_warnings", [{}])[0]
            actions.append({
                "tier": "REVIEW-REQUIRED",
                "action": (f"Renew certificate "
                           f"'{cert_info.get('alias', 'tls-cert')}' "
                           f"before expiry"),
                "file": cert_info.get("store",
                                      "src/main/resources/truststore.jks"),
                "change_key": (f"Certificate alias: "
                               f"{cert_info.get('alias')}"),
                "current_val": (f"Expires in "
                                f"{cert_info.get('expiry_days', '?')} days"),
                "new_val": "Renew and update Kubernetes TLS secret",
                "rationale": ("Proactive alert — certificate will expire "
                              "before next renewal window causing mTLS "
                              "failures."),
                "risk": "LOW if renewed proactively; CRITICAL if expired",
                "rollback": ("Re-import previous certificate if renewal "
                             "causes issues"),
                "auto_apply": False,
            })

        elif cat == "config_drift":
            actions.append({
                "tier": "REVIEW-REQUIRED",
                "action": (f"Check feature flag state for "
                           f"endpoint '{endpoint}'"),
                "file": ("src/main/resources/application.yml or "
                         "feature flag dashboard"),
                "change_key": (f"feature.flag."
                               f"{endpoint.strip('/').replace('/', '_').upper()}"),
                "current_val": "UNKNOWN — zero traffic does not establish flag state",
                "new_val": "ON — re-enable if outage was unintentional",
                "rationale": ("Zero traffic warrants checking routing, demand and "
                              "flag history; it does not prove a flag change."),
                "risk": "UNKNOWN — confirm why the flag was disabled before enabling",
                "rollback": "Toggle flag back to OFF",
                "auto_apply": False,
            })

        elif cat == "traffic_spike":
            actions.append({
                "tier": "REVIEW-REQUIRED",
                "action": "Scale pod replicas to handle increased traffic",
                "file": "k8s/overlays/prod/kustomization.yaml",
                "change_key": "spec.replicas",
                "current_val": "UNKNOWN — inspect deployed replica count",
                "new_val": "Determine from capacity, quotas and downstream limits",
                "rationale": ("Traffic is above normal. Scaling pods "
                              "prevents resource exhaustion."),
                "risk": "UNKNOWN — scaling can overload shared dependencies",
                "rollback": "Restore the recorded pre-change replica count",
                "auto_apply": False,
            })

    return {
        "endpoint":     endpoint,
        "rca":          rca,
        "actions":      actions,
        "safe_count":   sum(1 for a in actions if a["tier"] == "SAFE"),
        "review_count": sum(1 for a in actions
                            if a["tier"] == "REVIEW-REQUIRED"),
    }


def apply_safe_fixes(remediations: list, config_path: str) -> list:
    """Reject legacy automatic writes; retain the import for explicit migration.

    A replacement executor needs scoped targets, observed preconditions,
    authorization, rollback and an independent functional recovery check.
    """
    raise RuntimeError(
        "Automatic YAML remediation is disabled: use reviewed, scoped actions "
        "with preconditions and independent recovery verification."
    )
