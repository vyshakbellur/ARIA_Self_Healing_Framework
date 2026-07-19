#!/usr/bin/env python3
"""
ARIA: Autonomous Remediation and Incident Avoidance
Main CLI Entry Point

Five-layer architecture:
  Layer 1  Telemetry Ingestion
  Layer 2  Anomaly Detection
  Layer 2b Alert Validation Gate
  Layer 3  Root Cause Analysis (Rule-based + LLM)
  Layer 4  Remediation
  Layer 5  Smart Escalation

Usage:
  python3 -m aria.cli --scenario timeout
  python3 -m aria.cli --scenario all --system trainticket
  python3 -m aria.cli --benchmark --data-dir aria_live/data/data --experiments E1 E2 E3
"""

import argparse
import sys
from copy import deepcopy
from datetime import datetime, timezone

from aria.config.baselines import get_baseline
from aria.config.codebase_graphs import get_codebase_graph
from aria.layers.detection import detect_anomalies
from aria.layers.rca import analyze_root_cause
from aria.layers.remediation import generate_remediation


SCENARIOS = ["timeout", "certificate", "circuit_breaker",
             "auth_failure", "traffic_spike", "config_drift"]


def inject_scenario(baseline: dict, scenario: str,
                    system: str = "portfolio") -> dict:
    """Inject a failure scenario into a baseline snapshot.

    Returns a modified copy of the baseline with the specified fault.
    """
    snapshot = deepcopy(baseline)
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    if system == "trainticket":
        _inject_trainticket(snapshot, scenario)
    else:
        _inject_portfolio(snapshot, scenario)

    snapshot["_timestamp"] = ts
    return snapshot


def _inject_trainticket(snapshot, scenario):
    """Inject faults for TrainTicket system."""
    if scenario == "timeout":
        for ep, data in snapshot.items():
            if isinstance(data, dict) and data.get("downstream") == "orderService":
                data["statuses"] = {"504": 0.94, "200": 0.04, "500": 0.02}
                data["avg_time_ms"] = 3200
                data["slow_ratio_3s"] = 0.94
        snapshot["_scenario"] = "timeout"
        snapshot["_circuit_breaker"] = {
            "orderService": "OPEN", "paymentService": "CLOSED",
            "userService": "CLOSED", "routeService": "CLOSED",
            "contactsService": "CLOSED", "stationService": "CLOSED"
        }
    elif scenario == "certificate":
        snapshot["_scenario"] = "certificate"
        snapshot["_cert_warnings"] = [
            {"alias": "ts-payment-cert", "expiry_days": 12,
             "store": "src/main/resources/truststore.jks"},
        ]
    elif scenario == "circuit_breaker":
        for ep, data in snapshot.items():
            if isinstance(data, dict) and data.get("downstream") == "orderService":
                data["statuses"] = {"503": 1.0}
                data["avg_time_ms"] = 5
        snapshot["_scenario"] = "circuit_breaker"
        snapshot["_circuit_breaker"] = {"orderService": "OPEN"}
    elif scenario == "auth_failure":
        if "/api/v1/user/profile" in snapshot:
            snapshot["/api/v1/user/profile"]["statuses"] = {
                "401": 0.95, "200": 0.05}
        snapshot["_scenario"] = "auth_failure"
    elif scenario == "traffic_spike":
        if "/api/v1/travel/booking" in snapshot:
            snapshot["/api/v1/travel/booking"]["tpm"] = 600
        snapshot["_scenario"] = "traffic_spike"
    elif scenario == "config_drift":
        if "/api/v1/contacts/list" in snapshot:
            snapshot["/api/v1/contacts/list"]["tpm"] = 0
            snapshot["/api/v1/contacts/list"]["statuses"] = {}
        snapshot["_scenario"] = "config_drift"
    else:
        snapshot["_scenario"] = "healthy"


def _inject_portfolio(snapshot, scenario):
    """Inject faults for Portfolio system."""
    if scenario == "timeout":
        for ep, data in snapshot.items():
            if isinstance(data, dict) and data.get("downstream") == "portfolioData":
                data["statuses"] = {"504": 0.94, "200": 0.04, "500": 0.02}
                data["avg_time_ms"] = 3200
                data["slow_ratio_3s"] = 0.94
        snapshot["_scenario"] = "timeout"
        snapshot["_circuit_breaker"] = {
            "portfolioData": "OPEN", "accountData": "CLOSED",
            "marketData": "CLOSED"
        }
    elif scenario == "certificate":
        snapshot["_scenario"] = "certificate"
        snapshot["_cert_warnings"] = [
            {"alias": "gator-api-cert", "expiry_days": 12,
             "store": "src/main/resources/truststore.jks"},
        ]
    elif scenario == "circuit_breaker":
        for ep, data in snapshot.items():
            if isinstance(data, dict) and data.get("downstream") == "portfolioData":
                data["statuses"] = {"503": 1.0}
                data["avg_time_ms"] = 5
        snapshot["_scenario"] = "circuit_breaker"
        snapshot["_circuit_breaker"] = {"portfolioData": "OPEN"}
    elif scenario == "auth_failure":
        if "/monthly-balances" in snapshot:
            snapshot["/monthly-balances"]["statuses"] = {
                "403": 0.98, "200": 0.02}
        if "/pdfdoc/list" in snapshot:
            snapshot["/pdfdoc/list"]["statuses"] = {
                "401": 0.97, "200": 0.03}
        snapshot["_scenario"] = "auth_failure"
    elif scenario == "traffic_spike":
        if "/portfolio/summary-options" in snapshot:
            snapshot["/portfolio/summary-options"]["tpm"] = 520
        if "/portfolio/positions" in snapshot:
            snapshot["/portfolio/positions"]["tpm"] = 610
        snapshot["_scenario"] = "traffic_spike"
    elif scenario == "config_drift":
        if "/portfolio/allocations" in snapshot:
            snapshot["/portfolio/allocations"]["tpm"] = 0
            snapshot["/portfolio/allocations"]["statuses"] = {}
        snapshot["_scenario"] = "config_drift"
    else:
        snapshot["_scenario"] = "healthy"


def run_scenario(scenario: str, system: str = "portfolio") -> dict:
    """Run a single ARIA scenario end-to-end."""
    baseline = get_baseline(system)
    codebase_graph = get_codebase_graph(system)

    # Layer 1: Generate telemetry
    snapshot = inject_scenario(baseline, scenario, system)

    # Layer 2: Detect anomalies
    anomalies = detect_anomalies(snapshot, baseline)

    # Layer 3: Root cause analysis
    rcas = []
    for anomaly in anomalies:
        rca = analyze_root_cause(anomaly, snapshot, codebase_graph)
        rcas.append(rca)

    # Layer 4: Remediation
    remediations = []
    for rca, anomaly in zip(rcas, anomalies):
        rem = generate_remediation(rca, anomaly, snapshot, system)
        remediations.append(rem)

    return {
        "scenario": scenario,
        "system": system,
        "anomalies": anomalies,
        "rcas": rcas,
        "remediations": remediations,
        "snapshot": snapshot,
    }


def print_scenario_report(result: dict):
    """Print a human-readable report for a scenario run."""
    scenario = result["scenario"]
    system = result["system"]
    anomalies = result["anomalies"]
    rcas = result["rcas"]
    remediations = result["remediations"]

    print(f"\n{'=' * 60}")
    print(f"  ARIA Report: {scenario.upper()} ({system})")
    print(f"{'=' * 60}")
    print(f"  Anomalies Detected: {len(anomalies)}")

    for i, (anomaly, rca, rem) in enumerate(
            zip(anomalies, rcas, remediations)):
        print(f"\n  [{i+1}] {anomaly['endpoint']}")
        print(f"      Severity: {anomaly['severity_score']:.3f} "
              f"({anomaly['level']})")
        print(f"      Downstream: {anomaly['downstream']}")

        if rca["root_causes"]:
            top = rca["root_causes"][0]
            print(f"      Root Cause: {top['cause']}")
            print(f"      Confidence: {top['probability']:.0%}")
            print(f"      Category: {top['category']}")

        if rem["actions"]:
            act = rem["actions"][0]
            print(f"      Fix: {act['action']}")
            print(f"      Tier: {act['tier']}")

    print(f"\n{'=' * 60}\n")


def main():
    parser = argparse.ArgumentParser(
        description="ARIA: Autonomous Remediation and Incident Avoidance")

    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # Simulate command
    sim = subparsers.add_parser("simulate",
                                help="Run fault injection scenarios")
    sim.add_argument("--scenario", default="all",
                     choices=SCENARIOS + ["all"],
                     help="Scenario to run")
    sim.add_argument("--system", default="portfolio",
                     choices=["portfolio", "trainticket"],
                     help="Target system")

    # Benchmark command
    bench = subparsers.add_parser("benchmark",
                                  help="Run RCAEval benchmark experiments")
    bench.add_argument("--data-dir", required=True,
                       help="Path to RCAEval data directory")
    bench.add_argument("--experiments", nargs="+",
                       default=["E1", "E2"],
                       help="Experiments to run")
    bench.add_argument("--llm-provider", default="ollama",
                       choices=["gemini", "openai", "ollama"])
    bench.add_argument("--llm-api-key", help="API key for LLM")
    bench.add_argument("--max-cases", type=int, help="Max cases")
    bench.add_argument("--output-dir", default="aria_benchmark_results")

    # Extract command
    extract = subparsers.add_parser("extract",
                                    help="Extract knowledge graph from repos")
    extract.add_argument("--system", required=True,
                         choices=["train-ticket", "online-boutique",
                                  "sock-shop"])
    extract.add_argument("--target-dir",
                         default="aria/knowledge_graph/repos")

    args = parser.parse_args()

    if args.command == "simulate" or args.command is None:
        # Default: run simulation
        if not hasattr(args, 'scenario'):
            args.scenario = "all"
            args.system = "portfolio"

        scenarios = SCENARIOS if args.scenario == "all" else [args.scenario]
        for scenario in scenarios:
            result = run_scenario(scenario, args.system)
            print_scenario_report(result)

    elif args.command == "benchmark":
        from aria.benchmark import run_experiments
        run_experiments(
            data_dir=args.data_dir,
            experiments=args.experiments,
            output_dir=args.output_dir,
            llm_provider=args.llm_provider,
            llm_api_key=args.llm_api_key,
            max_cases=args.max_cases,
        )

    elif args.command == "extract":
        from aria.knowledge_graph.extractor import (
            clone_repo, extract_service_graph, graph_to_aria_format)
        repo_path = clone_repo(args.system, args.target_dir)
        if repo_path:
            graph = extract_service_graph(repo_path, args.system)
            print(f"Extracted {len(graph)} services")


if __name__ == "__main__":
    main()
