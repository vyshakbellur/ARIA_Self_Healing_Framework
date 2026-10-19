"""Validate alternate RCAEval layout and completed prompt identity before resume."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from aria.benchmark.rcaeval_io import read_case_telemetry, split_metrics_at_injection
from aria.experiments.cli import _digest
from aria.experiments.execution import case_record_from_dict, graph_from_topology_artifact
from aria.experiments.runner import GenerationResponse, run_case_treatments
from aria.experiments.spec import ExperimentSpec, ModelSpec
from aria.experiments.telemetry_context import build_metric_context, filter_metric_frame


def load_spec(path: Path) -> ExperimentSpec:
    value = json.loads(path.read_text(encoding="utf-8"))
    model = ModelSpec(**value.pop("model"))
    for field in (
        "selected_case_ids",
        "secondary_outcomes",
        "treatments",
    ):
        value[field] = tuple(value[field])
    for field in (
        "topology_artifact_sha256_by_system",
        "graph_sha256_by_system",
        "topology_normalization_sha256_by_system",
        "primary_comparisons",
    ):
        value[field] = tuple(tuple(item) for item in value[field])
    return ExperimentSpec(model=model, **value)


def checkpoint_rows(checkpoint_directory: Path, case_id: str) -> list[dict[str, object]]:
    matches = list(checkpoint_directory.glob(f"*-{case_id}.jsonl"))
    if len(matches) != 1:
        raise ValueError(f"expected one checkpoint for {case_id}, found {len(matches)}")
    return [json.loads(line) for line in matches[0].read_text().splitlines() if line]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--run-directory", type=Path, required=True)
    parser.add_argument("--data-root", type=Path, required=True)
    arguments = parser.parse_args()

    repository = arguments.repository.resolve()
    run_directory = arguments.run_directory.resolve()
    data_root = arguments.data_root.resolve()
    artifacts = repository / "experiments/artifacts"
    manifest = json.loads((artifacts / "rcaeval_manifest_afeacb11.json").read_text())
    split = json.loads((artifacts / "context_fidelity_split_v1.json").read_text())
    cases = {row["case_id"]: case_record_from_dict(row) for row in manifest["cases"]}
    selected = tuple(split["confirmatory_case_ids"])

    missing = []
    for case_id in selected:
        case = cases[case_id]
        directory = data_root / case_id
        expected = ["metrics.parquet"]
        if "logs" in case.modalities:
            expected.append("logs.parquet")
        if "traces" in case.modalities:
            expected.append("traces.parquet")
        absent = [name for name in expected if not (directory / name).is_file()]
        if absent:
            missing.append((case_id, absent))
    if missing:
        raise ValueError(f"{len(missing)} confirmatory cases have missing files: {missing[:5]}")

    spec_paths = list(run_directory.glob("confirmatory-gemma3-4b-*.spec.json"))
    if len(spec_paths) != 1:
        raise ValueError(f"expected one Gemma spec, found {len(spec_paths)}")
    spec = load_spec(spec_paths[0])
    checkpoint_directories = list(run_directory.glob("confirmatory-gemma3-4b-*.checkpoints"))
    if len(checkpoint_directories) != 1:
        raise ValueError("expected one Gemma checkpoint directory")
    checkpoint_directory = checkpoint_directories[0]
    completed = tuple(
        case_id
        for case_id in selected
        if list(checkpoint_directory.glob(f"*-{case_id}.jsonl"))
    )

    topology_values = {
        system: json.loads(
            (artifacts / f"rcaeval_{system}_trace_topology_v2.json").read_text()
        )
        for system in ("ob", "tt")
    }
    graphs = {
        system: graph_from_topology_artifact(value)
        for system, value in topology_values.items()
    }
    checked_rows = 0
    for case_id in completed:
        case = cases[case_id]
        telemetry = read_case_telemetry(data_root / case_id, case)
        graph = graphs[case.system]
        metrics, excluded = filter_metric_frame(telemetry.metrics, frozenset(graph))
        before, after = split_metrics_at_injection(
            metrics,
            case.inject_time,
            pre_seconds=spec.telemetry_pre_seconds,
            post_seconds=spec.telemetry_post_seconds,
        )
        context = build_metric_context(before, after, max_metrics=spec.telemetry_max_metrics)
        recomputed = run_case_treatments(
            case=case,
            experiment_spec=spec,
            telemetry_context=context,
            graph=graph,
            model_call=lambda _prompt: GenerationResponse(
                text=json.dumps(
                    {
                        "root_cause_service": case.root_cause_service,
                        "fault_type": case.fault_type,
                        "reasoning": "identity validation only",
                    }
                )
            ),
            telemetry_input_metric_count=len(telemetry.metrics.columns) - 1,
            telemetry_retained_metric_count=len(metrics.columns) - 1,
            telemetry_excluded_metrics=excluded,
        )
        stored = {str(row["treatment"]): row for row in checkpoint_rows(checkpoint_directory, case_id)}
        if len(stored) != len(spec.treatments):
            raise ValueError(f"incomplete stored treatment block for {case_id}")
        for row in recomputed:
            prior = stored[row.treatment]
            for field in (
                "prompt",
                "prompt_sha256",
                "context_sha256",
                "telemetry_context_sha256",
                "telemetry_input_metric_count",
                "telemetry_retained_metric_count",
                "telemetry_excluded_metrics_sha256",
                "graph_sha256",
                "execution_order",
            ):
                if getattr(row, field) != prior[field]:
                    raise ValueError(f"{case_id}/{row.treatment} differs in {field}")
            checked_rows += 1

    report = {
        "canonical_manifest_sha256": manifest["manifest_sha256"],
        "confirmatory_selection_sha256": split["confirmatory_sha256"],
        "data_root": str(data_root),
        "data_root_case_directory_count": len(list(data_root.iterdir())),
        "selected_file_contracts_valid": len(selected),
        "completed_cases_compared": len(completed),
        "completed_prompt_rows_byte_identical": checked_rows,
        "validation_sha256": _digest(
            {
                "manifest": manifest["manifest_sha256"],
                "selection": split["confirmatory_sha256"],
                "completed": list(completed),
                "rows": checked_rows,
            }
        ),
    }
    destination = run_directory / "resume-data-validation.json"
    destination.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
