"""
ARIA Layer 4: Risk-Tiered Remediation Engine

Generates remediation actions based on RCA results. Actions are tiered:
  - SAFE: Config-only changes that can be auto-applied (e.g., increase timeout)
  - REVIEW-REQUIRED: Changes needing human approval (e.g., auth rotation)

Also includes apply_safe_fixes() for auto-applying SAFE-tier changes
to application.yml configuration files.
"""

import shutil
from pathlib import Path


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
                "tier": "SAFE",
                "action": "Increase circuit breaker waitDurationInOpenState",
                "file": "src/main/resources/application.yml",
                "change_key": graph.get("cb_wait_key"),
                "current_val": graph.get("cb_wait_val"),
                "new_val": "60s",
                "rationale": (f"CB is OPEN; extending wait duration prevents "
                              f"rapid re-open cycling while downstream recovers."),
                "risk": "LOW",
                "rollback": ("Revert waitDurationInOpenState to previous "
                             "value and restart pod"),
                "auto_apply": True,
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
                    f"timeout {graph.get('timeout_val', '3s')} causes 504 "
                    f"for all requests. Increasing to {new_timeout} "
                    f"accommodates observed p95 latency."
                ),
                "risk": "LOW — within SLA bounds for this endpoint",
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
                "current_val": "OFF (inferred from zero traffic)",
                "new_val": "ON — re-enable if outage was unintentional",
                "rationale": ("TPM dropped to 0 post-deployment. Likely a "
                              "feature flag was inadvertently toggled."),
                "risk": ("LOW — re-enabling a disabled flag restores "
                         "previous behavior"),
                "rollback": "Toggle flag back to OFF",
                "auto_apply": False,
            })

        elif cat == "traffic_spike":
            actions.append({
                "tier": "SAFE",
                "action": "Scale pod replicas to handle increased traffic",
                "file": "k8s/overlays/prod/kustomization.yaml",
                "change_key": "spec.replicas",
                "current_val": "2",
                "new_val": "5",
                "rationale": ("Traffic is above normal. Scaling pods "
                              "prevents resource exhaustion."),
                "risk": "LOW — additional cost, fully reversible",
                "rollback": ("Scale replicas back to 2 once traffic "
                             "normalizes"),
                "auto_apply": True,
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
    """Apply SAFE-tier fixes to application.yml and return applied changes.

    Creates a backup (.aria_backup) before modifying the config file.
    """
    applied = []
    config_file = Path(config_path)
    if not config_file.exists():
        return applied

    content = config_file.read_text()
    original = content

    for rem in remediations:
        for action in rem["actions"]:
            if action["tier"] == "SAFE" and action["auto_apply"]:
                key = action.get("change_key", "")
                old_val = action.get("current_val", "")
                new_val = action.get("new_val", "")

                yaml_key = key.split(".")[-1] if key else None
                if yaml_key and old_val and new_val:
                    pattern = f"{yaml_key}: {old_val}"
                    replacement = f"{yaml_key}: {new_val}"
                    if pattern in content:
                        content = content.replace(pattern, replacement, 1)
                        applied.append({
                            "endpoint": rem["endpoint"],
                            "file":     "application.yml",
                            "key":      key,
                            "old_val":  old_val,
                            "new_val":  new_val,
                            "action":   action["action"],
                        })

    if content != original:
        backup_path = config_file.with_suffix(".yml.aria_backup")
        shutil.copy2(config_file, backup_path)
        config_file.write_text(content)

    return applied
