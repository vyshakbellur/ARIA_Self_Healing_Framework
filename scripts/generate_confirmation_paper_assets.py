"""Generate manuscript tables and a forest plot from verified primary artifacts."""
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main():
    repo = Path(__file__).resolve().parents[1]
    run = repo / "experiments/runs/context-fidelity-confirmatory-v1"
    analysis_path = run / "confirmatory-analysis.json"
    analysis = json.loads(analysis_path.read_text())
    claimed = analysis.pop("analysis_sha256")
    actual = hashlib.sha256(json.dumps(analysis, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if actual != claimed:
        raise ValueError("analysis hash mismatch")
    for model in analysis["models"].values():
        path = run / model["result_file"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != model["result_file_sha256"]:
            raise ValueError("terminal artifact hash mismatch")
    out = repo / "aria_paper/generated/confirmation-v1"
    out.mkdir(parents=True, exist_ok=True)
    tables = ["<!-- Generated; edit the generator, not numerical cells. -->", "",
              "| Model | Treatment | Service AC@1 | Fault accuracy | Joint accuracy |",
              "|---|---|---:|---:|---:|"]
    plot_rows = []
    for name, model in analysis["models"].items():
        for treatment, metrics in model["treatments"].items():
            cells = [f"{metrics[k]['correct']}/{metrics[k]['total']} ({metrics[k]['accuracy_percent']:.2f}%)"
                     for k in ("service_correct", "fault_type_correct", "joint_correct")]
            tables.append(f"| {name} | {treatment} | " + " | ".join(cells) + " |")
        for comparator in ("labels_only", "shuffled"):
            value = model["paired_comparisons"][f"service_correct:faithful-vs-{comparator}"]
            plot_rows.append((name, comparator, value))
    tables += ["", "| Model | Faithful versus | Difference (pp) | 95% cluster CI | Holm p |",
               "|---|---|---:|---|---:|"]
    for name, comparator, value in plot_rows:
        tables.append(f"| {name} | {comparator} | {value['difference_percentage_points']:+.2f} | "
                      f"[{value['ci_low_percentage_points']:+.2f}, {value['ci_high_percentage_points']:+.2f}] | "
                      f"{value['holm_adjusted_cluster_sign_flip_pvalue']:.4f} |")
    tables += ["", "Service AC@1 is primary; fault and joint outcomes are secondary. All failures remain in denominators.",
               "Intervals resample the 12 system/root-cause-service clusters; Holm correction covers two contrasts per model.",
               "All primary intervals include zero; this is not an equivalence test."]
    (out / "tables.md").write_text("\n".join(tables) + "\n")
    baseline = repo / "experiments/runs/canonical-baro-v1/README.md"
    baseline_text = baseline.read_text() if baseline.exists() else "Canonical BARO run is in progress; results pending."
    template = (repo / "aria_paper/paper_v4_template.md").read_text()
    manuscript = template.replace("{{CONFIRMATION_TABLES}}", "\n".join(tables))
    manuscript = manuscript.replace("{{BASELINE_TABLE}}", baseline_text.replace("# Canonical BARO comparison", ""))
    followup = repo / "experiments/runs/readiness-evaluation-v3/README.md"
    followup_analysis_path = followup.parent / "analysis.json"
    followup_analysis = json.loads(followup_analysis_path.read_text())
    followup_claimed = followup_analysis.pop("analysis_sha256")
    if hashlib.sha256(json.dumps(followup_analysis, sort_keys=True, separators=(",", ":")).encode()).hexdigest() != followup_claimed:
        raise ValueError("follow-up analysis hash mismatch")
    for relative, expected in followup_analysis["input_sha256"].items():
        if hashlib.sha256((repo / relative).read_bytes()).hexdigest() != expected:
            raise ValueError("follow-up input hash mismatch")
    followup_text = followup.read_text() if followup.exists() else "Paired baseline analysis pending."
    size = followup_analysis["model_size_replication"]
    if size["status"] != "complete":
        raise ValueError("complete size replication required")
    size_table = ["", "### Gemma 3 12B endpoint accuracy", "",
                  "| Treatment | Service AC@1 | Fault accuracy | Joint accuracy |",
                  "|---|---:|---:|---:|"]
    for treatment, metrics in size["accuracies"].items():
        cells = [f"{metrics[k]['correct']}/{metrics[k]['total']} ({100 * metrics[k]['correct'] / metrics[k]['total']:.2f}%)"
                 for k in ("service_correct", "fault_type_correct", "joint_correct")]
        size_table.append(f"| {treatment} | " + " | ".join(cells) + " |")
    followup_text += "\n".join(size_table) + "\n"
    manuscript = manuscript.replace("{{BASELINE_EVALUATION}}", followup_text.replace("# Follow-up evaluation", ""))
    (out / "paper_v4_working.md").write_text(manuscript)
    fig, ax = plt.subplots(figsize=(8.5, 3.4), layout="constrained")
    for index, (name, comparator, value) in enumerate(plot_rows):
        center = value["difference_percentage_points"]
        ax.errorbar(center, index, xerr=[[center - value["ci_low_percentage_points"]],
                                        [value["ci_high_percentage_points"] - center]],
                    fmt="o", capsize=5, color="#245B82" if "gemma" in name else "#B45A30")
    ax.axvline(0, color="0.45", linestyle="--", linewidth=1)
    ax.set_yticks(range(len(plot_rows)), [f"{n}: faithful − {c.replace('_', ' ')}" for n, c, _ in plot_rows])
    ax.invert_yaxis()
    ax.set_xlabel("Service AC@1 difference (percentage points), 95% cluster bootstrap CI")
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(out / "primary_effects.png", dpi=200)
    fig.savefig(out / "primary_effects.pdf")
    plt.close(fig)
    provenance = {"analysis_payload_sha256": claimed,
                  "analysis_file_sha256": hashlib.sha256(analysis_path.read_bytes()).hexdigest(),
                  "generator_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  "output_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                    for p in (out / "tables.md", out / "primary_effects.png", out / "primary_effects.pdf", out / "paper_v4_working.md")},
                  "template_sha256": hashlib.sha256((repo / "aria_paper/paper_v4_template.md").read_bytes()).hexdigest(),
                  "baseline_report_sha256": hashlib.sha256(baseline.read_bytes()).hexdigest() if baseline.exists() else None,
                  "followup_report_sha256": hashlib.sha256(followup.read_bytes()).hexdigest() if followup.exists() else None}
    provenance["followup_analysis_payload_sha256"] = followup_claimed
    provenance["followup_analysis_file_sha256"] = hashlib.sha256(followup_analysis_path.read_bytes()).hexdigest()
    (out / "provenance.json").write_text(json.dumps(provenance, indent=2, sort_keys=True) + "\n")
    print(out)


if __name__ == "__main__":
    main()
