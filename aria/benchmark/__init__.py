"""
ARIA Benchmark: Experiments Runner

Runs ARIA against the RCAEval benchmark dataset (375 real failure cases).
Supports both rule-based and LLM-powered RCA, producing comparison metrics.

Experiments:
  E1 — Detection accuracy (can ARIA detect the anomaly?)
  E2 — Rule-based RCA accuracy (correct root cause service identification)
  E3 — LLM RCA accuracy (Gemini/Ollama vs. ground truth)
  E4 — Detection rate by system (OB vs SS vs TT breakdown)
  E5 — Fault-type accuracy heatmap
"""

import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from aria.benchmark.metrics import evaluate_rca_prediction, summarize_rca_outcomes
from aria.layers.detection import detect_anomalies
from aria.layers.llm_rca import llm_analyze_root_cause
from aria.layers.rca import analyze_root_cause


# ─────────────────────────────────────────────────────────────────────────────
# RCAEval Data Adapter
# ─────────────────────────────────────────────────────────────────────────────
def detect_system(case_name: str) -> str:
    """Detect which microservice system a case belongs to."""
    if case_name.startswith("re1ob_") or "online-boutique" in case_name:
        return "online-boutique"
    elif case_name.startswith("re1tt_") or "train-ticket" in case_name:
        return "train-ticket"
    elif case_name.startswith("re1ss_") or "sock-shop" in case_name:
        return "sock-shop"
    return "unknown"


def detect_fault_type(case_name: str) -> str:
    """Extract the fault type from the case name.

    Format: re1ob_adservice_cpu_1 → fault_type = CPU
    The fault type is the second-to-last segment before the case number.
    """
    parts = case_name.split("_")
    # Pattern: re1{system}_{service}_{fault}_{number}
    # Check each part for known fault types
    for part in parts:
        if part in ("cpu", "mem", "delay", "disk", "loss", "network"):
            return part.upper()
    return "UNKNOWN"


def extract_ground_truth_service(case_name: str) -> str:
    """Extract the ground truth root cause service from the case name.

    Format: re1ob_adservice_cpu_1 → service = adservice
    Format: re1tt_ts-order-service_cpu_1 → service = ts-order-service
    """
    # Remove the prefix (re1ob_, re1tt_, re1ss_)
    if case_name.startswith("re1ob_"):
        rest = case_name[6:]  # after "re1ob_"
    elif case_name.startswith("re1tt_"):
        rest = case_name[6:]
    elif case_name.startswith("re1ss_"):
        rest = case_name[6:]
    else:
        return ""

    # rest = "adservice_cpu_1" → split from right, take everything before fault_number
    fault_types = {"cpu", "mem", "delay", "disk", "loss", "network"}
    parts = rest.split("_")

    # Find the fault type token, everything before it is the service name
    service_parts = []
    for part in parts:
        if part in fault_types:
            break
        service_parts.append(part)

    return "_".join(service_parts) if service_parts else ""


def load_case_data(case_dir: Path) -> tuple:
    """Load metrics.json and split into baseline + current ARIA snapshots.

    RCAEval cases have time series where a fault is injected midway.
    We use the first 25% of data points as the baseline (healthy)
    and the last 25% as the current (degraded) snapshot.

    Returns:
        Tuple of (baseline_snapshot, current_snapshot) in ARIA format,
        or (None, None) if loading fails.
    """
    metrics_file = case_dir / "metrics.json"
    if not metrics_file.exists():
        return None, None

    try:
        raw = json.loads(metrics_file.read_text())
    except Exception:
        return None, None

    # Group metrics by service
    service_metrics = {}  # {service: {metric: [[ts, val], ...]}}
    for key, values in raw.items():
        parts = key.rsplit("_", 1)
        if len(parts) != 2:
            continue
        service_name, metric = parts

        if not isinstance(values, list) or len(values) < 10:
            continue

        service_metrics.setdefault(service_name, {})[metric] = values

    # Build baseline and current snapshots from time series splits
    baseline_services = {}
    current_services = {}

    for service_name, metrics in service_metrics.items():
        # Find the time series length from any metric
        any_ts = next(iter(metrics.values()))
        n = len(any_ts)
        baseline_end = n // 4       # First 25% = healthy
        current_start = 3 * n // 4  # Last 25% = after fault injection

        base_data = _build_service_entry(
            service_name, metrics, 0, baseline_end)
        curr_data = _build_service_entry(
            service_name, metrics, current_start, n)

        endpoint = f"/api/{service_name.replace('-', '/')}"
        baseline_services[endpoint] = base_data
        current_services[endpoint] = curr_data

    return baseline_services, current_services


def _build_service_entry(service_name: str, metrics: dict,
                         start: int, end: int) -> dict:
    """Build an ARIA service entry from a slice of time series data.

    Computes mean values for the given window [start, end) of each metric.
    Uses None for metrics with no data, so missing data is distinguishable
    from stable-at-zero data.
    """
    import statistics

    entry = {
        "_service_name": service_name,
        "method": "GET",
        "downstream": "unknown",
        "statuses": {"200": 1.0, "500": 0.0},
        "avg_time_ms": None,        # None = no latency data available
        "avg_time_stddev": None,
        "tpm": None,                # None = no workload data available
        "tpm_stddev": None,
        "slow_ratio_3s": 0.0,
        "response_size_bytes": 0,
        "_cpu_usage": 0.0,
        "_memory_usage": 0.0,
        "_error_rate": 0.0,
        "_latency_p99": 0.0,
    }

    for metric, ts_data in metrics.items():
        window = ts_data[start:end]
        if not window:
            continue

        vals = [pt[1] if isinstance(pt, list) else pt for pt in window]
        vals = [v for v in vals if isinstance(v, (int, float))]
        if not vals:
            continue

        mean_val = statistics.mean(vals)
        try:
            std_val = statistics.stdev(vals) if len(vals) > 1 else 0.0
        except (TypeError, AttributeError):
            std_val = 0.0

        if metric == "cpu":
            entry["_cpu_usage"] = mean_val
        elif metric == "mem":
            entry["_memory_usage"] = mean_val
        elif metric in ("latency", "rt", "response_time",
                         "latency-50", "latency-90", "latency-99"):
            # Use the highest percentile available for latency
            if metric in ("latency-90", "latency-99"):
                # Convert seconds to milliseconds if value < 10
                ms_val = mean_val * 1000 if mean_val < 10 else mean_val
                current = entry.get("avg_time_ms") or 0
                entry["avg_time_ms"] = max(current, ms_val)
                entry["avg_time_stddev"] = max(std_val * 1000
                                                if mean_val < 10
                                                else std_val, 1.0)
            elif metric == "latency-50":
                ms_val = mean_val * 1000 if mean_val < 10 else mean_val
                if entry.get("avg_time_ms") is None:  # not yet set by p90/p99
                    entry["avg_time_ms"] = ms_val
                    entry["avg_time_stddev"] = max(std_val * 1000
                                                    if mean_val < 10
                                                    else std_val, 1.0)
            else:
                entry["avg_time_ms"] = mean_val
                entry["avg_time_stddev"] = max(std_val, 1.0)
        elif metric in ("error", "errors", "error_rate"):
            entry["_error_rate"] = mean_val
            if mean_val > 0.05:
                entry["statuses"] = {
                    "200": round(max(0, 1 - mean_val), 3),
                    "500": round(min(1, mean_val), 3),
                }
        elif metric in ("workload", "load"):
            # workload/load = requests/sec, convert to TPM
            entry["tpm"] = mean_val * 60 if mean_val < 100 else mean_val
            entry["tpm_stddev"] = max(std_val * 60 if mean_val < 100
                                      else std_val, 1.0)

    return entry


# ─────────────────────────────────────────────────────────────────────────────
# Dynamic Codebase Graph Builder
# ─────────────────────────────────────────────────────────────────────────────
def build_dynamic_graph(snapshot: dict, system: str) -> dict:
    """Build a codebase knowledge graph from snapshot service names."""
    graph = {}
    for endpoint, data in snapshot.items():
        if endpoint.startswith("_"):
            continue
        service_name = data.get("_service_name", endpoint.split("/")[-1])
        class_name = "".join(
            w.capitalize() for w in service_name.replace("-", "_").split("_"))

        graph[endpoint] = {
            "controller": f"{class_name}Controller",
            "service": f"{class_name}ServiceImpl",
            "feign_client": f"{class_name}Client.call()",
            "downstream_url": f"https://{service_name}.{system}.internal",
            "cb_instance": service_name,
            "timeout_key": (f"resilience4j.timelimiter.instances."
                            f"{service_name}.timeoutDuration"),
            "timeout_val": "3s",
            "cb_wait_key": (f"resilience4j.circuitbreaker.instances."
                            f"{service_name}.waitDurationInOpenState"),
            "cb_wait_val": "30s",
            "auth_class": f"{class_name}SecurityConfig",
        }
    return graph


# ─────────────────────────────────────────────────────────────────────────────
# Experiment Runner
# ─────────────────────────────────────────────────────────────────────────────
def run_experiments(data_dir: str,
                    experiments: list,
                    output_dir: str = None,
                    llm_provider: str = "ollama",
                    llm_api_key: str = None,
                    llm_model: str = None,
                    source_graph: dict = None,
                    max_cases: int = None) -> dict:
    """Run the full experiment suite on RCAEval cases.

    Args:
        data_dir: Path to RCAEval data directory
        experiments: List of experiment IDs to run (E1, E2, E3, etc.)
        output_dir: Directory for result files
        llm_provider: LLM provider for E3 (gemini, openai, ollama)
        llm_api_key: API key for LLM provider
        llm_model: Model name override
        source_graph: Pre-extracted source code graph for LLM context
        max_cases: Maximum number of cases to process (None = all)

    Returns:
        Dict with experiment results and summary statistics.
    """
    data_path = Path(data_dir)
    experiments = [e.upper() for e in experiments]  # Normalize: e1 → E1

    if not data_path.exists():
        print(f"Data directory not found: {data_dir}")
        return {}

    # Find all case directories
    case_dirs = sorted([
        d for d in data_path.iterdir()
        if d.is_dir() and d.name.startswith("re1")
    ])

    if max_cases:
        case_dirs = case_dirs[:max_cases]

    total = len(case_dirs)
    print("\nARIA Benchmark Runner")
    print(f"{'=' * 60}")
    print(f"Cases: {total}")
    print(f"Experiments: {', '.join(experiments)}")
    print(f"LLM Provider: {llm_provider}" if "E3" in experiments else "")
    print()

    # Results storage
    results = {
        "metadata": {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "total_cases": total,
            "experiments": experiments,
            "llm_provider": llm_provider if "E3" in experiments else None,
        },
        "cases": [],
        "summary": {},
    }

    # Counters
    detected = 0
    rule_outcomes = []
    llm_outcomes = []
    rule_status_counts = {}
    llm_status_counts = {}
    system_counts = {}
    fault_counts = {}
    llm_latencies = []

    for i, case_dir in enumerate(case_dirs, 1):
        case_name = case_dir.name
        system = detect_system(case_name)
        fault_type = detect_fault_type(case_name)
        ground_truth = extract_ground_truth_service(case_name)

        # Track by system and fault type
        sys_key = system
        system_counts.setdefault(sys_key, {"total": 0, "detected": 0,
                                            "rca_rule": 0, "rca_llm": 0})
        system_counts[sys_key]["total"] += 1

        fault_counts.setdefault(fault_type, {"total": 0, "detected": 0,
                                              "rca_rule": 0, "rca_llm": 0})
        fault_counts[fault_type]["total"] += 1

        case_result = {
            "case": case_name,
            "system": system,
            "fault_type": fault_type,
            "ground_truth": ground_truth,
        }

        # Load and split time series into baseline vs current
        baseline, snapshot = load_case_data(case_dir)
        if not snapshot or not baseline:
            case_result["data_status"] = "load_error"
            if "E2" in experiments:
                outcome = evaluate_rca_prediction(None, ground_truth, None, fault_type)
                rule_outcomes.append(outcome)
                rule_status_counts["load_error"] = (
                    rule_status_counts.get("load_error", 0) + 1
                )
            if "E3" in experiments:
                outcome = evaluate_rca_prediction(None, ground_truth, None, fault_type)
                llm_outcomes.append(outcome)
                llm_status_counts["load_error"] = (
                    llm_status_counts.get("load_error", 0) + 1
                )
            results["cases"].append(case_result)
            continue

        codebase_graph = build_dynamic_graph(snapshot, system)
        case_result["data_status"] = "loaded"
        case_result["services_found"] = len(snapshot)

        # ── E1: Detection ───────────────────────────────────────────────
        needs_detection = any(name in experiments for name in ("E1", "E2", "E3"))
        anomalies = detect_anomalies(snapshot, baseline) if needs_detection else []
        if needs_detection:
            case_result["anomalies_detected"] = len(anomalies)
            if anomalies:
                detected += 1
                system_counts[sys_key]["detected"] += 1
                fault_counts[fault_type]["detected"] += 1
                case_result["top_anomaly"] = anomalies[0]["endpoint"]
                case_result["top_severity"] = anomalies[0]["severity_score"]

        # ── E2: Rule-based RCA ──────────────────────────────────────────
        if "E2" in experiments:
            rule_status = "not_detected"
            rule_service = None
            rule_fault = None
            if anomalies:
                rca = analyze_root_cause(anomalies[0], snapshot, codebase_graph)
                rule_fault = (rca["root_causes"][0]["category"]
                              if rca["root_causes"] else "none")
                endpoint = rca.get("endpoint", "")
                rule_service = snapshot.get(endpoint, {}).get("_service_name")
                rule_status = "success"
                case_result["rca_rule_service"] = rule_service
                case_result["rca_rule_fault"] = rule_fault

            outcome = evaluate_rca_prediction(
                rule_service, ground_truth, rule_fault, fault_type
            )
            rule_outcomes.append(outcome)
            rule_status_counts[rule_status] = rule_status_counts.get(rule_status, 0) + 1
            case_result["rca_rule_status"] = rule_status
            case_result["rca_rule_service_correct"] = outcome.service_correct
            case_result["rca_rule_fault_type_correct"] = outcome.fault_type_correct
            case_result["rca_rule_joint_correct"] = outcome.joint_correct
            case_result["rca_rule_correct"] = outcome.service_correct
            if outcome.service_correct:
                system_counts[sys_key]["rca_rule"] += 1
                fault_counts[fault_type]["rca_rule"] += 1

        # ── E3: LLM RCA ────────────────────────────────────────────────
        if "E3" in experiments:
            llm_status = "not_detected"
            outcome = evaluate_rca_prediction(None, ground_truth, None, fault_type)
            if anomalies:
                try:
                    # Get source files for LLM context if available
                    source_files = None
                    if source_graph:
                        for svc_data in source_graph.values():
                            if svc_data.get("source_files"):
                                source_files = svc_data["source_files"]
                                break

                    llm_result = llm_analyze_root_cause(
                        baseline_snapshot=baseline,
                        current_snapshot=snapshot,
                        codebase_graph=codebase_graph,
                        provider=llm_provider,
                        api_key=llm_api_key,
                        model=llm_model,
                        source_files=source_files,
                    )

                    case_result["rca_llm_service"] = llm_result.get(
                        "root_cause_service", "unknown")
                    case_result["rca_llm_fault"] = llm_result.get(
                        "fault_type", "UNKNOWN")
                    case_result["rca_llm_confidence"] = llm_result.get(
                        "confidence", 0)
                    case_result["rca_llm_reasoning"] = llm_result.get(
                        "reasoning", "")
                    case_result["rca_llm_latency_ms"] = llm_result.get(
                        "latency_ms", 0)
                    llm_latencies.append(llm_result.get("latency_ms", 0))

                    # Evaluate localization and classification separately.
                    outcome = evaluate_rca_prediction(
                        predicted_service=case_result["rca_llm_service"],
                        expected_service=ground_truth,
                        predicted_fault_type=case_result["rca_llm_fault"],
                        expected_fault_type=fault_type,
                    )
                    llm_status = "success"

                    # Rate limiting for API calls
                    if llm_provider != "ollama":
                        time.sleep(0.5)

                except Exception as error:
                    llm_status = "inference_error"
                    case_result["rca_llm_error"] = str(error)

            llm_outcomes.append(outcome)
            llm_status_counts[llm_status] = llm_status_counts.get(llm_status, 0) + 1
            case_result["rca_llm_status"] = llm_status
            case_result["rca_llm_service_correct"] = outcome.service_correct
            case_result["rca_llm_fault_type_correct"] = outcome.fault_type_correct
            case_result["rca_llm_joint_correct"] = outcome.joint_correct
            case_result["rca_llm_correct"] = outcome.service_correct
            if outcome.service_correct:
                system_counts[sys_key]["rca_llm"] += 1
                fault_counts[fault_type]["rca_llm"] += 1

        results["cases"].append(case_result)

        # Progress
        if i % 25 == 0 or i == total:
            pct = i / total * 100
            print(f"  [{i:3d}/{total}] {pct:5.1f}% — "
                  f"Detection: {detected}/{i} "
                  f"({detected/i*100:.1f}%)")

    # ── Summary ─────────────────────────────────────────────────────────
    rule_metrics = summarize_rca_outcomes(rule_outcomes)
    llm_metrics = summarize_rca_outcomes(llm_outcomes)
    results["summary"] = {
        "detection_rate": round(detected / max(total, 1) * 100, 1),
        "rca_rule_service_ac_at_1": (
            rule_metrics["service_ac_at_1"] if "E2" in experiments else None
        ),
        "rca_rule_fault_type_accuracy": (
            rule_metrics["fault_type_accuracy"] if "E2" in experiments else None
        ),
        "rca_rule_joint_accuracy": (
            rule_metrics["joint_accuracy"] if "E2" in experiments else None
        ),
        "rca_rule_evaluated": rule_metrics["evaluated"] if "E2" in experiments else 0,
        "rca_rule_status_counts": rule_status_counts,
        "rca_llm_service_ac_at_1": (
            llm_metrics["service_ac_at_1"] if "E3" in experiments else None
        ),
        "rca_llm_fault_type_accuracy": (
            llm_metrics["fault_type_accuracy"] if "E3" in experiments else None
        ),
        "rca_llm_joint_accuracy": (
            llm_metrics["joint_accuracy"] if "E3" in experiments else None
        ),
        "rca_llm_evaluated": llm_metrics["evaluated"] if "E3" in experiments else 0,
        "rca_llm_status_counts": llm_status_counts,
        "by_system": system_counts,
        "by_fault_type": fault_counts,
        "llm_avg_latency_ms": (round(
            sum(llm_latencies) / max(len(llm_latencies), 1), 1)
            if llm_latencies else None),
    }

    # Print summary table
    print(f"\n{'=' * 60}")
    print("RESULTS SUMMARY")
    print(f"{'=' * 60}")
    print(f"Detection Rate:    {results['summary']['detection_rate']}%")
    if results['summary']['rca_rule_service_ac_at_1'] is not None:
        print(f"RCA Rule Service AC@1: "
              f"{results['summary']['rca_rule_service_ac_at_1']}%")
    if results['summary']['rca_llm_service_ac_at_1'] is not None:
        print(f"RCA LLM Service AC@1:  "
              f"{results['summary']['rca_llm_service_ac_at_1']}%")
        print(f"RCA LLM Fault Accuracy: "
              f"{results['summary']['rca_llm_fault_type_accuracy']}%")
        print(f"RCA LLM Joint Accuracy: "
              f"{results['summary']['rca_llm_joint_accuracy']}%")
        print(f"LLM Avg Latency:   "
              f"{results['summary']['llm_avg_latency_ms']}ms")

    print("\nBy System:")
    for sys_name, counts in sorted(system_counts.items()):
        det_rate = (counts["detected"] / max(counts["total"], 1) * 100)
        rca_rate = (counts["rca_rule"] / max(counts["detected"], 1) * 100)
        print(f"  {sys_name:20s} — Detection: {det_rate:.1f}%  "
              f"RCA-Rule: {rca_rate:.1f}%")

    print("\nBy Fault Type:")
    for fault, counts in sorted(fault_counts.items()):
        det_rate = (counts["detected"] / max(counts["total"], 1) * 100)
        rca_rate = (counts["rca_rule"] / max(counts["detected"], 1) * 100)
        print(f"  {fault:10s} — Detection: {det_rate:.1f}%  "
              f"RCA-Rule: {rca_rate:.1f}%")

    # Save results
    if output_dir:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        out_path = Path(output_dir) / f"run_{ts}"
        out_path.mkdir(parents=True, exist_ok=True)

        (out_path / "results.json").write_text(
            json.dumps(results, indent=2, default=str))
        print(f"\n✓ Results saved to {out_path}")

    return results


# ─────────────────────────────────────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="ARIA Benchmark Runner on RCAEval Dataset")
    parser.add_argument("--data-dir", required=True,
                        help="Path to RCAEval data directory")
    parser.add_argument("--experiments", nargs="+",
                        default=["E1", "E2"],
                        choices=["E1", "E2", "E3", "E4", "E5"],
                        help="Experiments to run")
    parser.add_argument("--output-dir",
                        default="aria_benchmark_results",
                        help="Output directory for results")
    parser.add_argument("--llm-provider",
                        default="ollama",
                        choices=["gemini", "openai", "ollama"],
                        help="LLM provider for E3")
    parser.add_argument("--llm-api-key",
                        help="API key (or set via env var)")
    parser.add_argument("--llm-model",
                        help="Model name override")
    parser.add_argument("--max-cases", type=int,
                        help="Max cases to process")

    args = parser.parse_args()

    api_key = args.llm_api_key or os.environ.get(
        "GOOGLE_API_KEY", os.environ.get("OPENAI_API_KEY"))

    run_experiments(
        data_dir=args.data_dir,
        experiments=args.experiments,
        output_dir=args.output_dir,
        llm_provider=args.llm_provider,
        llm_api_key=api_key,
        llm_model=args.llm_model,
        max_cases=args.max_cases,
    )
