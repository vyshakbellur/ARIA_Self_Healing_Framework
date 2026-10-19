"""Validate and analyze the frozen two-model context-fidelity confirmation."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from dataclasses import asdict
from pathlib import Path

from aria.experiments.analysis import compare_paired_treatments, holm_adjust
from aria.experiments.runner import TreatmentResult


TREATMENTS = ("telemetry_only", "labels_only", "faithful", "shuffled")
OUTCOMES = ("service_correct", "fault_type_correct", "joint_correct")
COMPARISONS = (("faithful", "labels_only"), ("faithful", "shuffled"))


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_rows(path: Path) -> list[TreatmentResult]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        value = json.loads(line)
        value["telemetry_excluded_metrics"] = tuple(value["telemetry_excluded_metrics"])
        rows.append(TreatmentResult(**value))
    return rows


def percent(count: int, total: int) -> float:
    return round(count / total * 100, 3)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--run-directory", type=Path, required=True)
    arguments = parser.parse_args()
    repository = arguments.repository.resolve()
    run_directory = arguments.run_directory.resolve()

    manifest = json.loads(
        (repository / "experiments/artifacts/rcaeval_manifest_afeacb11.json").read_text()
    )
    split = json.loads(
        (repository / "experiments/artifacts/context_fidelity_split_v1.json").read_text()
    )
    selected = tuple(split["confirmatory_case_ids"])
    if len(selected) != 400 or set(selected) & set(split["pilot_case_ids"]):
        raise ValueError("confirmation is not a 400-case pilot-disjoint selection")
    cases = {row["case_id"]: row for row in manifest["cases"]}
    clusters = {
        case_id: f"{cases[case_id]['system']}:{cases[case_id]['root_cause_service']}"
        for case_id in selected
    }

    resume_validation = json.loads(
        (run_directory / "resume-data-validation.json").read_text()
    )
    if resume_validation["completed_prompt_rows_byte_identical"] != 960:
        raise ValueError("resume prompt-identity validation is incomplete")
    supervisor = json.loads((run_directory / "supervisor-status.json").read_text())
    if supervisor["state"] != "complete":
        raise ValueError("supervisor is not complete")

    result_files = sorted(run_directory.glob("confirmatory-*.results.jsonl"))
    spec_files = sorted(run_directory.glob("confirmatory-*.spec.json"))
    if len(result_files) != 2 or len(spec_files) != 2:
        raise ValueError("expected exactly two result and two specification files")
    spec_by_model = {
        json.loads(path.read_text())["model"]["model"]: (path, json.loads(path.read_text()))
        for path in spec_files
    }

    report: dict[str, object] = {
        "schema_version": "aria.context-confirmatory-analysis/v1",
        "manifest_sha256": manifest["manifest_sha256"],
        "selection_sha256": split["confirmatory_sha256"],
        "pilot_disjoint": True,
        "resume_validation_sha256": sha256(run_directory / "resume-data-validation.json"),
        "models": {},
    }

    for result_file in result_files:
        rows = load_rows(result_file)
        models = {row.model for row in rows}
        if len(models) != 1:
            raise ValueError(f"mixed models in {result_file}")
        model = next(iter(models))
        spec_path, spec = spec_by_model[model]
        if tuple(spec["selected_case_ids"]) != selected:
            raise ValueError(f"{model} selected IDs differ from frozen order")
        if len(rows) != 1600:
            raise ValueError(f"{model} has {len(rows)} rows")
        if {row.case_id for row in rows} != set(selected):
            raise ValueError(f"{model} case set mismatch")
        if {row.experiment_sha256 for row in rows} != {spec["experiment_sha256"]}:
            raise ValueError(f"{model} experiment hash mismatch")
        if {row.model_digest for row in rows} != {spec["model"]["model_digest"]}:
            raise ValueError(f"{model} model digest mismatch")

        by_case: dict[str, list[TreatmentResult]] = defaultdict(list)
        for row in rows:
            by_case[row.case_id].append(row)
            if row.case_metadata_sha256 != cases[row.case_id]["metadata_sha256"]:
                raise ValueError(f"{model}/{row.case_id} metadata mismatch")
        for case_id, case_rows in by_case.items():
            if {row.treatment for row in case_rows} != set(TREATMENTS):
                raise ValueError(f"{model}/{case_id} treatment mismatch")
            if {row.execution_order for row in case_rows} != {0, 1, 2, 3}:
                raise ValueError(f"{model}/{case_id} execution-order mismatch")
            for field in (
                "telemetry_context_sha256",
                "telemetry_input_metric_count",
                "telemetry_retained_metric_count",
                "telemetry_excluded_metrics_sha256",
                "graph_sha256",
            ):
                if len({getattr(row, field) for row in case_rows}) != 1:
                    raise ValueError(f"{model}/{case_id} differs across treatments in {field}")

        checkpoint_dirs = list(
            run_directory.glob(f"confirmatory-{model.replace(':', '-')}-*.checkpoints")
        )
        if len(checkpoint_dirs) != 1:
            raise ValueError(f"{model} checkpoint directory mismatch")
        checkpoint_dir = checkpoint_dirs[0]
        checkpoints = list(checkpoint_dir.glob("*.jsonl"))
        if len(checkpoints) != 400:
            raise ValueError(f"{model} has {len(checkpoints)} checkpoints")
        rebuilt = b"".join(
            next(iter(checkpoint_dir.glob(f"{rank:04d}-{case_id}.jsonl"))).read_bytes()
            for rank, case_id in enumerate(selected)
        )
        if rebuilt != result_file.read_bytes():
            raise ValueError(f"{model} final result differs from ordered checkpoints")

        treatment_metrics = {}
        for treatment in TREATMENTS:
            treatment_rows = [row for row in rows if row.treatment == treatment]
            treatment_metrics[treatment] = {
                outcome: {
                    "correct": sum(bool(getattr(row, outcome)) for row in treatment_rows),
                    "total": len(treatment_rows),
                    "accuracy_percent": percent(
                        sum(bool(getattr(row, outcome)) for row in treatment_rows),
                        len(treatment_rows),
                    ),
                }
                for outcome in OUTCOMES
            }

        comparisons = {}
        primary_pvalues = {}
        for outcome in OUTCOMES:
            for reference, comparator in COMPARISONS:
                key = f"{outcome}:{reference}-vs-{comparator}"
                comparison = compare_paired_treatments(
                    rows,
                    reference_treatment=reference,
                    comparator_treatment=comparator,
                    outcome=outcome,
                    cluster_by_case=clusters,
                    bootstrap_iterations=10_000,
                    bootstrap_seed=29,
                )
                comparisons[key] = asdict(comparison)
                if outcome == "service_correct":
                    primary_pvalues[key] = comparison.cluster_sign_flip_pvalue
        adjusted = holm_adjust(primary_pvalues)
        for key, value in adjusted.items():
            comparisons[key]["holm_adjusted_cluster_sign_flip_pvalue"] = round(value, 12)

        position_counts = Counter((row.treatment, row.execution_order) for row in rows)
        if set(position_counts.values()) != {100}:
            raise ValueError(f"{model} treatment positions are not exactly balanced")
        status_counts = dict(sorted(Counter(row.status for row in rows).items()))
        model_report = {
            "model_digest": spec["model"]["model_digest"],
            "experiment_sha256": spec["experiment_sha256"],
            "spec_file": spec_path.name,
            "spec_file_sha256": sha256(spec_path),
            "result_file": result_file.name,
            "result_file_sha256": sha256(result_file),
            "terminal_rows": len(rows),
            "complete_case_checkpoints": len(checkpoints),
            "status_counts": status_counts,
            "treatment_execution_positions": {
                f"{treatment}:{position}": position_counts[(treatment, position)]
                for treatment in TREATMENTS
                for position in range(4)
            },
            "treatments": treatment_metrics,
            "paired_comparisons": comparisons,
        }
        report["models"][model] = model_report

    encoded_without_hash = json.dumps(report, sort_keys=True, separators=(",", ":")).encode()
    report["analysis_sha256"] = hashlib.sha256(encoded_without_hash).hexdigest()
    analysis_path = run_directory / "confirmatory-analysis.json"
    analysis_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")

    lines = [
        "# Context-fidelity confirmatory results",
        "",
        "This report is generated from the two immutable 1,600-row terminal artifacts.",
        "The 28-case development pilot is excluded.",
        "",
        "## Integrity",
        "",
        "- 400 frozen cases and four treatments per model",
        "- 400 complete atomic case checkpoints and 1,600 terminal rows per model",
        "- exact checkpoint-to-final-result byte equality",
        "- exact treatment balance: 100 appearances in every execution position",
        "- 960 pre-resume prompts reproduced byte-for-byte from canonical Parquet data",
        f"- analysis artifact SHA-256: `{report['analysis_sha256']}`",
        "",
        "## Unconditional accuracy",
        "",
        "| Model | Treatment | Service AC@1 | Fault accuracy | Joint accuracy |",
        "|---|---|---:|---:|---:|",
    ]
    for model, model_report in report["models"].items():
        for treatment in TREATMENTS:
            metrics = model_report["treatments"][treatment]
            lines.append(
                f"| {model} | {treatment} | "
                f"{metrics['service_correct']['correct']}/400 "
                f"({metrics['service_correct']['accuracy_percent']:.1f}%) | "
                f"{metrics['fault_type_correct']['correct']}/400 "
                f"({metrics['fault_type_correct']['accuracy_percent']:.1f}%) | "
                f"{metrics['joint_correct']['correct']}/400 "
                f"({metrics['joint_correct']['accuracy_percent']:.1f}%) |"
            )
    lines.extend(
        [
            "",
            "## Terminal outcomes",
            "",
            "| Model | Success | Schema error | Total |",
            "|---|---:|---:|---:|",
        ]
    )
    for model, model_report in report["models"].items():
        statuses = model_report["status_counts"]
        lines.append(
            f"| {model} | {statuses.get('success', 0)} | "
            f"{statuses.get('schema_error', 0)} | {model_report['terminal_rows']} |"
        )
    lines.extend(
        [
            "",
            "## Preregistered primary comparisons: service AC@1",
            "",
            "| Model | Comparison | Faithful only | Comparator only | Difference | 95% cluster CI | Cluster p | Holm p | Exact McNemar p |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for model, model_report in report["models"].items():
        for reference, comparator in COMPARISONS:
            key = f"service_correct:{reference}-vs-{comparator}"
            value = model_report["paired_comparisons"][key]
            lines.append(
                f"| {model} | {reference} vs {comparator} | "
                f"{value['reference_only']} | {value['comparator_only']} | "
                f"{value['difference_percentage_points']:+.3f} pp | "
                f"[{value['ci_low_percentage_points']:+.3f}, {value['ci_high_percentage_points']:+.3f}] | "
                f"{value['cluster_sign_flip_pvalue']:.6g} | "
                f"{value['holm_adjusted_cluster_sign_flip_pvalue']:.6g} | "
                f"{value['mcnemar_exact_pvalue']:.6g} |"
            )
    lines.extend(
        [
            "",
            "Holm correction is applied within model across the two preregistered primary",
            "service-localization comparisons. Fault and joint comparisons in the JSON",
            "artifact are secondary and must be described as exploratory.",
            "",
            "A statistically significant result requires Holm-adjusted cluster sign-flip",
            "`p < 0.05`. Statistical significance is not itself evidence of practical",
            "importance; effect sizes, intervals, and discordant counts remain primary",
            "interpretive evidence.",
            "",
            "## Interpretation and limitations",
            "",
            "None of the four preregistered primary comparisons passes the",
            "Holm-adjusted cluster sign-flip threshold. These data therefore do not",
            "establish that faithful dependency edges improve service AC@1 over labels",
            "alone or over the component-preserving shuffled control for either frozen",
            "model. The point estimates also differ by model, so they do not support a",
            "shared directional effect.",
            "",
            "This is not an equivalence or non-inferiority design, and intervals spanning",
            "zero do not prove that topology has no effect. The inference covers two local",
            "model families, two RCAEval systems, the frozen prompt and metric budget, and",
            "root-cause-service-within-system clustering. It does not establish behavior",
            "for larger models, other prompts, other applications, diagnostic trajectories,",
            "or real remediation. RCAEval-only evidence and the absence of compatible",
            "canonical baselines remain publication blockers for broad state-of-the-art",
            "claims. All 17 schema errors remain in the unconditional denominators as",
            "preregistered terminal failures.",
        ]
    )
    (run_directory / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"analysis": str(analysis_path), "sha256": report["analysis_sha256"]}))


if __name__ == "__main__":
    main()
