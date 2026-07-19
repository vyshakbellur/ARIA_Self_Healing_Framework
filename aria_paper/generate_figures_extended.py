#!/usr/bin/env python3
"""
ARIA Paper: Extended Statistical Figures (Bell Curves, Distributions, CDF, etc.)

Generates publication-quality statistical analysis figures from actual benchmark data.
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import json
import statistics
from pathlib import Path
from collections import defaultdict

# ─── Style ───────────────────────────────────────────────────────────────────
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
    "font.size": 11,
    "axes.titlesize": 13,
    "axes.labelsize": 12,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "figure.dpi": 200,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "axes.spines.top": False,
    "axes.spines.right": False,
})

C_BLUE = "#2563eb"
C_ORANGE = "#f59e0b"
C_GREEN = "#10b981"
C_RED = "#ef4444"
C_PURPLE = "#8b5cf6"
C_GRAY = "#6b7280"
C_CYAN = "#06b6d4"
FAULT_COLORS = {"CPU": C_RED, "MEM": C_PURPLE, "DELAY": C_ORANGE, "DISK": C_GRAY, "LOSS": C_CYAN}

import os

OUT_DIR = "aria_paper/figures"
os.makedirs(OUT_DIR, exist_ok=True)

# ─── Load Data ───────────────────────────────────────────────────────────────
import os

full_results = json.loads(Path("aria_benchmark_results/run_20260711_212545/results.json").read_text())
llm_results = json.loads(Path("aria_benchmark_results/run_20260711_213831/results.json").read_text())

full_cases = full_results["cases"]
llm_cases = llm_results["cases"]


# ═════════════════════════════════════════════════════════════════════════════
# FIG 7: Severity Score Distribution (Bell Curve / KDE) by Fault Type
# ═════════════════════════════════════════════════════════════════════════════
def fig7_severity_distributions():
    fig, ax = plt.subplots(figsize=(8, 5))

    fault_severities = defaultdict(list)
    for c in full_cases:
        if c.get("top_severity"):
            fault_severities[c["fault_type"]].append(c["top_severity"])

    from scipy.stats import gaussian_kde

    for fault in ["CPU", "MEM", "DELAY", "DISK", "LOSS"]:
        vals = fault_severities.get(fault, [])
        if len(vals) < 5:
            continue

        # KDE (smooth bell curve)
        kde = gaussian_kde(vals, bw_method=0.3)
        x = np.linspace(0, 1.2, 200)
        y = kde(x)
        ax.plot(x, y, linewidth=2.5, color=FAULT_COLORS[fault], label=fault)
        ax.fill_between(x, y, alpha=0.1, color=FAULT_COLORS[fault])

    ax.set_xlabel("Severity Score")
    ax.set_ylabel("Density")
    ax.set_title("Anomaly Severity Distribution by Fault Type (n=375)",
                 fontweight="bold")
    ax.legend(title="Fault Type", framealpha=0.9)
    ax.set_xlim(0, 1.1)

    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/fig7_severity_distributions.png")
    plt.close()
    print("  ok fig7_severity_distributions.png")


# ═════════════════════════════════════════════════════════════════════════════
# FIG 8: Anomaly Count Distribution (Histogram)
# ═════════════════════════════════════════════════════════════════════════════
def fig8_anomaly_count_histogram():
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))

    # Left: Distribution of anomaly counts per case
    counts = [c.get("anomalies_detected", 0) for c in full_cases]
    ax = axes[0]
    bins = range(0, max(counts) + 2)
    ax.hist(counts, bins=bins, color=C_BLUE, alpha=0.8, edgecolor="white",
            linewidth=1.5, align="left")
    ax.set_xlabel("Number of Anomalous Services Detected")
    ax.set_ylabel("Number of Cases")
    ax.set_title("Anomalies per Case", fontweight="bold")
    mean_count = statistics.mean(counts)
    ax.axvline(mean_count, color=C_RED, linestyle="--", linewidth=1.5)
    ax.text(mean_count + 0.3, ax.get_ylim()[1] * 0.9,
            f"Mean: {mean_count:.1f}", color=C_RED, fontsize=10)

    # Right: Services found per case by system
    ax = axes[1]
    systems = {"online-boutique": [], "sock-shop": [], "train-ticket": []}
    for c in full_cases:
        sys = c.get("system", "")
        if sys in systems:
            systems[sys].append(c.get("services_found", 0))

    positions = [1, 2, 3]
    bp = ax.boxplot([systems["online-boutique"], systems["sock-shop"],
                     systems["train-ticket"]],
                    positions=positions, widths=0.6, patch_artist=True,
                    boxprops=dict(facecolor=C_BLUE, alpha=0.3),
                    medianprops=dict(color=C_RED, linewidth=2))
    ax.set_xticks(positions)
    ax.set_xticklabels(["Online\nBoutique", "Sock\nShop", "Train\nTicket"])
    ax.set_ylabel("Services Observed")
    ax.set_title("Services per Case by System", fontweight="bold")

    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/fig8_anomaly_counts.png")
    plt.close()
    print("  ok fig8_anomaly_counts.png")


# ═════════════════════════════════════════════════════════════════════════════
# FIG 9: LLM Confidence Distribution (Bell Curve + Correct vs Incorrect)
# ═════════════════════════════════════════════════════════════════════════════
def fig9_llm_confidence():
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))

    correct_conf = [c["rca_llm_confidence"] for c in llm_cases
                    if c.get("rca_llm_correct") is True and c.get("rca_llm_confidence")]
    incorrect_conf = [c["rca_llm_confidence"] for c in llm_cases
                      if c.get("rca_llm_correct") is False and c.get("rca_llm_confidence")]

    # Left: Histogram of confidence
    ax = axes[0]
    bins = np.arange(0.3, 1.05, 0.05)
    ax.hist(correct_conf, bins=bins, alpha=0.7, color=C_GREEN, label="Correct",
            edgecolor="white", linewidth=1)
    ax.hist(incorrect_conf, bins=bins, alpha=0.7, color=C_RED, label="Incorrect",
            edgecolor="white", linewidth=1)
    ax.set_xlabel("LLM Confidence Score")
    ax.set_ylabel("Count")
    ax.set_title("LLM Confidence: Correct vs Incorrect", fontweight="bold")
    ax.legend()

    # Right: Latency distribution
    ax = axes[1]
    latencies = [c["rca_llm_latency_ms"] / 1000 for c in llm_cases
                 if c.get("rca_llm_latency_ms")]

    ax.hist(latencies, bins=20, color=C_PURPLE, alpha=0.8, edgecolor="white")
    ax.set_xlabel("LLM Inference Latency (seconds)")
    ax.set_ylabel("Count")
    ax.set_title("LLM Response Time Distribution", fontweight="bold")
    mean_lat = statistics.mean(latencies)
    p95_lat = sorted(latencies)[int(len(latencies) * 0.95)]
    ax.axvline(mean_lat, color=C_RED, linestyle="--", linewidth=1.5)
    ax.axvline(p95_lat, color=C_ORANGE, linestyle="--", linewidth=1.5)
    ax.text(mean_lat + 0.2, ax.get_ylim()[1] * 0.9,
            f"Mean: {mean_lat:.1f}s", color=C_RED, fontsize=9)
    ax.text(p95_lat + 0.2, ax.get_ylim()[1] * 0.75,
            f"P95: {p95_lat:.1f}s", color=C_ORANGE, fontsize=9)

    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/fig9_llm_confidence.png")
    plt.close()
    print("  ok fig9_llm_confidence.png")


# ═════════════════════════════════════════════════════════════════════════════
# FIG 10: Confusion Matrix — LLM Predicted Fault vs Actual Fault
# ═════════════════════════════════════════════════════════════════════════════
def fig10_confusion_matrix():
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    faults = ["CPU", "MEM", "DELAY", "DISK", "LOSS"]

    # LLM confusion matrix
    ax = axes[0]
    matrix = np.zeros((len(faults), len(faults)))
    for c in llm_cases:
        if c.get("rca_llm_fault") and c.get("fault_type"):
            actual = c["fault_type"]
            predicted = c["rca_llm_fault"].upper()
            if actual in faults:
                ai = faults.index(actual)
                if predicted in faults:
                    pi = faults.index(predicted)
                else:
                    # Map non-standard predictions
                    for fi, f in enumerate(faults):
                        if f in predicted or predicted in f:
                            pi = fi
                            break
                    else:
                        continue
                matrix[ai][pi] += 1

    # Normalize rows
    row_sums = matrix.sum(axis=1, keepdims=True)
    norm_matrix = np.divide(matrix, row_sums, where=row_sums != 0) * 100

    im = ax.imshow(norm_matrix, cmap="Blues", vmin=0, vmax=100)
    ax.set_xticks(range(len(faults)))
    ax.set_xticklabels(faults, fontsize=9)
    ax.set_yticks(range(len(faults)))
    ax.set_yticklabels(faults, fontsize=9)
    ax.set_xlabel("Predicted Fault Type")
    ax.set_ylabel("Actual Fault Type")
    ax.set_title("LLM Fault Type Confusion Matrix (%)", fontweight="bold")

    for i in range(len(faults)):
        for j in range(len(faults)):
            val = norm_matrix[i, j]
            color = "white" if val > 50 else "black"
            ax.text(j, i, f"{val:.0f}", ha="center", va="center",
                    fontsize=10, fontweight="bold", color=color)

    # Right: Service identification accuracy (did it find the right service?)
    ax = axes[1]
    svc_acc_by_fault = {}
    for fault in faults:
        correct = sum(1 for c in llm_cases
                      if c.get("fault_type") == fault and c.get("rca_llm_correct"))
        total = sum(1 for c in llm_cases
                    if c.get("fault_type") == fault and c.get("rca_llm_service"))
        svc_acc_by_fault[fault] = (correct / max(total, 1)) * 100

    x = np.arange(len(faults))
    bars = ax.bar(x, [svc_acc_by_fault[f] for f in faults], width=0.6,
                  color=[FAULT_COLORS[f] for f in faults], alpha=0.85,
                  edgecolor="white", linewidth=1.5)

    for bar, fault in zip(bars, faults):
        val = svc_acc_by_fault[fault]
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1.5,
                f"{val:.0f}%", ha="center", fontsize=10, fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(faults, fontweight="bold")
    ax.set_ylabel("Service ID Accuracy (%)")
    ax.set_ylim(0, 115)
    ax.set_title("LLM Root Cause Service Identification", fontweight="bold")

    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/fig10_confusion_matrix.png")
    plt.close()
    print("  ok fig10_confusion_matrix.png")


# ═════════════════════════════════════════════════════════════════════════════
# FIG 11: CDF — Detection Severity Score
# ═════════════════════════════════════════════════════════════════════════════
def fig11_severity_cdf():
    fig, ax = plt.subplots(figsize=(7, 5))

    for fault in ["CPU", "MEM", "DELAY", "DISK", "LOSS"]:
        severities = sorted([c["top_severity"] for c in full_cases
                            if c.get("top_severity") and c["fault_type"] == fault])
        if not severities:
            continue
        cdf_y = np.arange(1, len(severities) + 1) / len(severities)
        ax.step(severities, cdf_y, linewidth=2, color=FAULT_COLORS[fault],
                label=fault, where="post")

    ax.set_xlabel("Severity Score")
    ax.set_ylabel("Cumulative Proportion")
    ax.set_title("CDF of Anomaly Severity by Fault Type", fontweight="bold")
    ax.legend(title="Fault Type")
    ax.set_xlim(0, 1.05)
    ax.set_ylim(0, 1.05)

    # Add threshold lines
    for thresh, label in [(0.05, "INFO"), (0.3, "WATCH"),
                          (0.6, "WARNING"), (0.8, "CRITICAL")]:
        ax.axvline(thresh, color=C_GRAY, linestyle=":", alpha=0.4)
        ax.text(thresh + 0.01, 0.02, label, fontsize=7, color=C_GRAY,
                rotation=90)

    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/fig11_severity_cdf.png")
    plt.close()
    print("  ok fig11_severity_cdf.png")


# ═════════════════════════════════════════════════════════════════════════════
# FIG 12: Real Metric Deltas — CPU/Latency from Raw Time Series
# ═════════════════════════════════════════════════════════════════════════════
def fig12_metric_deltas():
    """Show actual metric deltas from a sample of RCAEval cases."""
    data_dir = Path("aria_live/data/data")

    fig, axes = plt.subplots(2, 2, figsize=(12, 9))

    # Panel A: CPU time series for a CPU fault case
    ax = axes[0, 0]
    case_dir = data_dir / "re1ob_adservice_cpu_1"
    if case_dir.exists():
        raw = json.loads((case_dir / "metrics.json").read_text())
        ts = raw.get("adservice_cpu", [])
        if ts:
            times = [(pt[0] - ts[0][0]) / 60 for pt in ts]  # minutes
            vals = [pt[1] for pt in ts]
            ax.plot(times, vals, linewidth=1.5, color=C_RED, alpha=0.8)
            # Mark baseline and current windows
            n = len(times)
            ax.axvspan(0, times[n // 4], alpha=0.1, color=C_GREEN, label="Baseline (25%)")
            ax.axvspan(times[3 * n // 4], times[-1], alpha=0.1, color=C_RED, label="Current (25%)")
            ax.set_title("CPU Fault: adservice CPU Usage", fontweight="bold")
            ax.set_xlabel("Time (minutes)")
            ax.set_ylabel("CPU Usage (%)")
            ax.legend(fontsize=8)

    # Panel B: Latency for a DELAY fault case
    ax = axes[0, 1]
    case_dir = data_dir / "re1ob_adservice_delay_1"
    if case_dir.exists():
        raw = json.loads((case_dir / "metrics.json").read_text())
        for metric_key in ["adservice_latency-90", "adservice_latency-50"]:
            ts = raw.get(metric_key, [])
            if ts:
                times = [(pt[0] - ts[0][0]) / 60 for pt in ts]
                vals = [pt[1] * 1000 for pt in ts]  # seconds -> ms
                label = "P90" if "90" in metric_key else "P50"
                ax.plot(times, vals, linewidth=1.5, alpha=0.8, label=label)
        n = len(times) if ts else 0
        if n > 0:
            ax.axvspan(0, times[n // 4], alpha=0.1, color=C_GREEN)
            ax.axvspan(times[3 * n // 4], times[-1], alpha=0.1, color=C_RED)
        ax.set_title("DELAY Fault: adservice Latency", fontweight="bold")
        ax.set_xlabel("Time (minutes)")
        ax.set_ylabel("Latency (ms)")
        ax.legend(fontsize=8)

    # Panel C: Memory for a MEM fault
    ax = axes[1, 0]
    case_dir = data_dir / "re1ob_adservice_mem_1"
    if case_dir.exists():
        raw = json.loads((case_dir / "metrics.json").read_text())
        ts = raw.get("adservice_mem", [])
        if ts:
            times = [(pt[0] - ts[0][0]) / 60 for pt in ts]
            vals = [pt[1] / 1e6 for pt in ts]  # bytes -> MB
            ax.plot(times, vals, linewidth=1.5, color=C_PURPLE, alpha=0.8)
            n = len(times)
            ax.axvspan(0, times[n // 4], alpha=0.1, color=C_GREEN, label="Baseline")
            ax.axvspan(times[3 * n // 4], times[-1], alpha=0.1, color=C_RED, label="Current")
        ax.set_title("MEM Fault: adservice Memory", fontweight="bold")
        ax.set_xlabel("Time (minutes)")
        ax.set_ylabel("Memory (MB)")
        ax.legend(fontsize=8)

    # Panel D: Multi-service CPU during a CPU fault (showing cascade)
    ax = axes[1, 1]
    case_dir = data_dir / "re1ob_adservice_cpu_1"
    if case_dir.exists():
        raw = json.loads((case_dir / "metrics.json").read_text())
        services = ["adservice", "frontend", "cartservice", "checkoutservice"]
        colors_svc = [C_RED, C_BLUE, C_ORANGE, C_GREEN]
        for svc, col in zip(services, colors_svc):
            ts = raw.get(f"{svc}_cpu", [])
            if ts:
                times = [(pt[0] - ts[0][0]) / 60 for pt in ts]
                vals = [pt[1] for pt in ts]
                ax.plot(times, vals, linewidth=1.5 if svc == "adservice" else 1,
                        color=col, alpha=0.9 if svc == "adservice" else 0.5,
                        label=svc)
        ax.set_title("CPU Fault: Multi-Service View (Cascade)", fontweight="bold")
        ax.set_xlabel("Time (minutes)")
        ax.set_ylabel("CPU Usage (%)")
        ax.legend(fontsize=8, loc="upper left")

    plt.suptitle("Raw Telemetry Time Series from RCAEval Dataset",
                 fontsize=14, fontweight="bold", y=1.01)
    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/fig12_metric_deltas.png")
    plt.close()
    print("  ok fig12_metric_deltas.png")


# ═════════════════════════════════════════════════════════════════════════════
# FIG 13: Pipeline Flow — Detection -> RCA Success Funnel
# ═════════════════════════════════════════════════════════════════════════════
def fig13_pipeline_funnel():
    fig, ax = plt.subplots(figsize=(8, 5))

    stages = ["Total\nCases", "Detected\n(E1)", "Rule RCA\nCorrect (E2)",
              "LLM RCA\nCorrect (E3)"]
    # Full pipeline: 375 -> 369 detected -> 317 rule correct
    # LLM pipeline (75 cases): 75 -> 74 detected -> 63 rule -> 67 LLM
    values_375 = [375, 369, 317, None]
    values_75 = [75, 74, 63, 67]

    x = np.arange(len(stages))
    width = 0.35

    bars1 = ax.bar(x[:3] - width / 2, [v for v in values_375[:3]],
                   width, label="Full (n=375)", color=C_BLUE, alpha=0.7,
                   edgecolor="white", linewidth=1.5)
    bars2 = ax.bar(x + width / 2, values_75, width,
                   label="Stratified (n=75)", color=C_GREEN, alpha=0.7,
                   edgecolor="white", linewidth=1.5)

    # Labels
    for bar, val in zip(bars1, values_375[:3]):
        if val:
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 5,
                    str(val), ha="center", fontsize=10, fontweight="bold",
                    color=C_BLUE)
    for bar, val in zip(bars2, values_75):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 2,
                str(val), ha="center", fontsize=10, fontweight="bold",
                color=C_GREEN)

    # Add percentage labels
    ax.text(1 - width / 2, 369 + 15, "98.4%", ha="center", fontsize=9, color=C_GRAY)
    ax.text(2 - width / 2, 317 + 15, "85.9%", ha="center", fontsize=9, color=C_GRAY)
    ax.text(2 + width / 2, 63 + 5, "85.1%", ha="center", fontsize=9, color=C_GRAY)
    ax.text(3 + width / 2, 67 + 5, "90.5%", ha="center", fontsize=9, color=C_GRAY)

    ax.set_xticks(x)
    ax.set_xticklabels(stages)
    ax.set_ylabel("Number of Cases")
    ax.set_title("ARIA Pipeline: Detection to Root Cause Analysis Funnel",
                 fontweight="bold")
    ax.legend()

    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/fig13_pipeline_funnel.png")
    plt.close()
    print("  ok fig13_pipeline_funnel.png")


# ═════════════════════════════════════════════════════════════════════════════
# FIG 14: Radar Chart — ARIA Performance Profile
# ═════════════════════════════════════════════════════════════════════════════
def fig14_radar_chart():
    fig, ax = plt.subplots(figsize=(7, 7), subplot_kw=dict(polar=True))

    categories = ["CPU\nDetection", "MEM\nDetection", "DELAY\nDetection",
                   "DISK\nDetection", "LOSS\nDetection",
                   "CPU\nRCA", "MEM\nRCA", "DELAY\nRCA",
                   "DISK\nRCA", "LOSS\nRCA"]

    rule_vals = [98.7, 100, 100, 98.7, 94.7, 97.3, 100, 78.7, 93.2, 59.2]
    llm_vals = [98.7, 100, 100, 98.7, 94.7, 100, 93.3, 86.7, 100, 71.4]

    # Scale to 0-1
    rule_scaled = [v / 100 for v in rule_vals]
    llm_scaled = [v / 100 for v in llm_vals]

    N = len(categories)
    angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
    angles += angles[:1]
    rule_scaled += rule_scaled[:1]
    llm_scaled += llm_scaled[:1]

    ax.plot(angles, rule_scaled, "o-", linewidth=2, color=C_BLUE,
            label="Rule-based", markersize=5)
    ax.fill(angles, rule_scaled, alpha=0.1, color=C_BLUE)
    ax.plot(angles, llm_scaled, "s-", linewidth=2, color=C_GREEN,
            label="LLM (Gemma 3)", markersize=5)
    ax.fill(angles, llm_scaled, alpha=0.1, color=C_GREEN)

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, fontsize=8)
    ax.set_ylim(0, 1.1)
    ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_yticklabels(["20%", "40%", "60%", "80%", "100%"], fontsize=8)
    ax.set_title("ARIA Performance Radar: Rule vs LLM",
                 fontweight="bold", pad=25)
    ax.legend(loc="lower right", bbox_to_anchor=(1.3, 0))

    plt.tight_layout()
    plt.savefig(f"{OUT_DIR}/fig14_radar_chart.png")
    plt.close()
    print("  ok fig14_radar_chart.png")


# ═════════════════════════════════════════════════════════════════════════════
# Generate all
# ═════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    print("Generating extended statistical figures...")
    print(f"Output: {OUT_DIR}/")
    print()

    fig7_severity_distributions()
    fig8_anomaly_count_histogram()
    fig9_llm_confidence()
    fig10_confusion_matrix()
    fig11_severity_cdf()
    fig12_metric_deltas()
    fig13_pipeline_funnel()
    fig14_radar_chart()

    print(f"\nAll 8 new figures saved to {OUT_DIR}/")
    print(f"Total figures now: 14 (fig1-fig14)")
