"""Resume complete case blocks from an immutable stored experiment specification."""

from __future__ import annotations

import argparse
import functools
import json
import os
from pathlib import Path

from aria.experiments.execution import (
    case_record_from_dict,
    execute_cases,
    graph_from_topology_artifact,
)
from aria.experiments.providers import call_ollama_json
from aria.experiments.runner import write_results_jsonl
from aria.experiments.spec import ExperimentSpec, ModelSpec, publication_source_sha256


def load_spec(path: Path) -> ExperimentSpec:
    value = json.loads(path.read_text(encoding="utf-8"))
    model = ModelSpec(**value.pop("model"))
    for field in ("selected_case_ids", "secondary_outcomes", "treatments"):
        value[field] = tuple(value[field])
    for field in (
        "topology_artifact_sha256_by_system",
        "graph_sha256_by_system",
        "topology_normalization_sha256_by_system",
        "primary_comparisons",
    ):
        value[field] = tuple(tuple(item) for item in value[field])
    return ExperimentSpec(model=model, **value)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--data-root", type=Path, required=True)
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--output-directory", type=Path, required=True)
    arguments = parser.parse_args()

    repository = arguments.repository.resolve()
    output_directory = arguments.output_directory.resolve()
    spec = load_spec(arguments.spec.resolve())
    if publication_source_sha256(repository) != spec.aria_source_sha256:
        raise ValueError("current publication source differs from the stored specification")
    if spec.phase != "confirmatory" or len(spec.selected_case_ids) != 400:
        raise ValueError("stored specification is not the frozen 400-case confirmation")

    artifacts = repository / "experiments/artifacts"
    manifest = json.loads((artifacts / "rcaeval_manifest_afeacb11.json").read_text())
    if manifest["manifest_sha256"] != spec.manifest_sha256:
        raise ValueError("manifest differs from stored specification")
    cases_by_id = {
        row["case_id"]: case_record_from_dict(row) for row in manifest["cases"]
    }
    cases = tuple(cases_by_id[case_id] for case_id in spec.selected_case_ids)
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

    model_slug = spec.model.model.replace(":", "-")
    stem = f"confirmatory-{model_slug}-{spec.experiment_sha256[:12]}"
    checkpoint_directory = output_directory / f"{stem}.checkpoints"
    result_path = output_directory / f"{stem}.results.jsonl"
    if result_path.exists():
        raise FileExistsError(f"final result already exists: {result_path}")
    expected_treatments = set(spec.treatments)

    def checkpoint_path(case_id: str) -> Path:
        rank = spec.selected_case_ids.index(case_id)
        return checkpoint_directory / f"{rank:04d}-{case_id}.jsonl"

    def load_checkpoint(case_id: str) -> list[dict[str, object]]:
        rows = [
            json.loads(line)
            for line in checkpoint_path(case_id).read_text().splitlines()
            if line.strip()
        ]
        if len(rows) != len(expected_treatments):
            raise ValueError(f"incomplete checkpoint for {case_id}")
        if {row.get("case_id") for row in rows} != {case_id}:
            raise ValueError(f"checkpoint case mismatch for {case_id}")
        if {row.get("treatment") for row in rows} != expected_treatments:
            raise ValueError(f"checkpoint treatment mismatch for {case_id}")
        if {row.get("experiment_sha256") for row in rows} != {spec.experiment_sha256}:
            raise ValueError(f"checkpoint specification mismatch for {case_id}")
        if {row.get("execution_order") for row in rows} != set(range(len(expected_treatments))):
            raise ValueError(f"checkpoint execution order mismatch for {case_id}")
        return rows

    completed = frozenset(
        case_id for case_id in spec.selected_case_ids if checkpoint_path(case_id).exists()
    )
    for case_id in completed:
        load_checkpoint(case_id)

    def save_checkpoint(case_id, case_results) -> None:
        destination = checkpoint_path(case_id)
        temporary = destination.with_suffix(".tmp")
        write_results_jsonl(temporary, case_results)
        os.replace(temporary, destination)
        print(
            f"checkpoint={spec.selected_case_ids.index(case_id) + 1}/400 case={case_id}",
            flush=True,
        )

    execute_cases(
        experiment_spec=spec,
        cases=cases,
        data_root=arguments.data_root.resolve(),
        graphs=graphs,
        model_call=functools.partial(call_ollama_json, model_spec=spec.model),
        completed_case_ids=completed,
        on_case_complete=save_checkpoint,
    )

    all_rows = []
    for case_id in spec.selected_case_ids:
        all_rows.extend(load_checkpoint(case_id))
    expected_rows = len(spec.selected_case_ids) * len(spec.treatments)
    if len(all_rows) != expected_rows:
        raise RuntimeError(f"incomplete matrix: got {len(all_rows)}, expected {expected_rows}")
    with result_path.open("x", encoding="utf-8") as output:
        for row in all_rows:
            output.write(
                json.dumps(
                    row,
                    ensure_ascii=True,
                    allow_nan=False,
                    separators=(",", ":"),
                    sort_keys=True,
                )
                + "\n"
            )
    print(f"results={result_path}")
    print(f"terminal_rows={len(all_rows)}")


if __name__ == "__main__":
    main()
