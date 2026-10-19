"""CLI for content-addressed context-fidelity pilot and confirmatory runs."""

from __future__ import annotations

import argparse
import functools
import hashlib
import json
import os
import subprocess
from pathlib import Path

from aria.experiments.context_treatments import ContextTreatment, graph_sha256
from aria.experiments.execution import (
    case_record_from_dict,
    execute_cases,
    graph_from_topology_artifact,
)
from aria.experiments.providers import call_ollama_json
from aria.experiments.runner import write_results_jsonl
from aria.experiments.spec import ModelSpec, build_experiment_spec, publication_source_sha256
from aria.experiments.telemetry_context import ROBUST_SCALE_POLICY_VERSION


def _digest(value: object) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _git_identity(repository: Path) -> str:
    commit = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=repository,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    dirty = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=repository,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return f"{commit}-dirty" if dirty else commit


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, default=Path.cwd())
    parser.add_argument("--data-root", type=Path, required=True)
    parser.add_argument("--selection", choices=("smoke", "pilot", "confirmatory"), required=True)
    parser.add_argument("--case-id", action="append", default=[])
    parser.add_argument("--model", required=True)
    parser.add_argument("--model-digest", required=True)
    parser.add_argument("--runtime-version", required=True)
    parser.add_argument("--output-directory", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=17)
    parser.add_argument(
        "--resume",
        action="store_true",
        help="resume from validated complete-case checkpoints",
    )
    arguments = parser.parse_args()

    repository = arguments.repository.resolve()
    artifacts = repository / "experiments/artifacts"
    manifest_value = json.loads(
        (artifacts / "rcaeval_manifest_afeacb11.json").read_text(encoding="utf-8")
    )
    split = json.loads(
        (artifacts / "context_fidelity_split_v1.json").read_text(encoding="utf-8")
    )
    if arguments.selection == "smoke":
        if not arguments.case_id:
            parser.error("--selection smoke requires at least one --case-id")
        selected_ids = tuple(sorted(arguments.case_id))
        selection_sha256 = _digest(
            {
                "parent_split_sha256": split["split_sha256"],
                "purpose": "engineering-smoke",
                "case_ids": selected_ids,
            }
        )
        experiment_id = "context-fidelity-engineering-smoke-v1"
        phase = "pilot"
    else:
        if arguments.case_id:
            parser.error("--case-id is only allowed for smoke runs")
        selected_ids = tuple(split[f"{arguments.selection}_case_ids"])
        selection_sha256 = split[f"{arguments.selection}_sha256"]
        experiment_id = f"context-fidelity-{arguments.selection}-v1"
        phase = arguments.selection

    cases_by_id = {
        value["case_id"]: case_record_from_dict(value) for value in manifest_value["cases"]
    }
    unknown = set(selected_ids) - set(cases_by_id)
    if unknown:
        raise ValueError(f"selection contains unknown cases: {sorted(unknown)}")
    cases = tuple(cases_by_id[case_id] for case_id in selected_ids)

    topology_values = {
        system: json.loads(
            (artifacts / f"rcaeval_{system}_trace_topology_v2.json").read_text(
                encoding="utf-8"
            )
        )
        for system in ("ob", "tt")
    }
    graphs = {
        system: graph_from_topology_artifact(value)
        for system, value in topology_values.items()
    }
    policy = json.loads(
        (repository / "experiments/config/rcaeval_trace_topology_v1.json").read_text(
            encoding="utf-8"
        )
    )
    model = ModelSpec(
        provider="ollama",
        model=arguments.model,
        model_digest=arguments.model_digest,
        runtime_version=arguments.runtime_version,
        temperature=0.0,
        seed=arguments.seed,
        max_output_tokens=256,
        top_p=0.9,
        top_k=40,
        context_window=8192,
        think=False,
    )
    specification = build_experiment_spec(
        experiment_id=experiment_id,
        protocol_version="0.2-draft",
        phase=phase,
        manifest_sha256=manifest_value["manifest_sha256"],
        selection_sha256=selection_sha256,
        selected_case_ids=selected_ids,
        dataset_repository="phamquiluan/RCAEval",
        dataset_revision="afeacb11bcc94dadfd1c8f483ee4377b2b8b614e",
        index_sha256="c49a288920dbba2e8e724679a14636d5c7eb2b45426bba14007ef79a6c0ab1bb",
        rcaeval_version="1.6.0",
        telemetry_pre_seconds=600,
        telemetry_post_seconds=600,
        telemetry_max_metrics=20,
        telemetry_ranking_method="absolute-robust-effect",
        telemetry_scale_policy_version=ROBUST_SCALE_POLICY_VERSION,
        topology_artifact_sha256_by_system={
            system: value["topology_sha256"] for system, value in topology_values.items()
        },
        graph_sha256_by_system={
            system: graph_sha256(graph) for system, graph in graphs.items()
        },
        topology_normalization_sha256_by_system={
            system: _digest(policy["systems"][system]) for system in ("ob", "tt")
        },
        shuffle_algorithm_version="directed-edge-swap-component-preserving/v2",
        treatment_seed=11,
        treatments=(
            ContextTreatment.TELEMETRY_ONLY,
            ContextTreatment.LABELS_ONLY,
            ContextTreatment.FAITHFUL,
            ContextTreatment.SHUFFLED,
        ),
        treatment_order_scheme="cyclic-latin-square-v1",
        treatment_order_seed=23,
        one_hop_anchor_policy="not-used",
        model=model,
        primary_outcome="service_correct",
        secondary_outcomes=("fault_type_correct", "joint_correct"),
        primary_comparisons=(("faithful", "labels_only"), ("faithful", "shuffled")),
        cluster_key="system-root-cause-service",
        multiplicity_method="holm",
        bootstrap_iterations=10_000,
        bootstrap_seed=29,
        inferential_test="cluster-sign-flip/v1",
        aria_git_commit=_git_identity(repository),
        aria_source_sha256=publication_source_sha256(repository),
    )

    arguments.output_directory.mkdir(parents=True, exist_ok=True)
    model_slug = arguments.model.replace(":", "-")
    stem = (
        f"{arguments.selection}-{model_slug}-"
        f"{specification.experiment_sha256[:12]}"
    )
    spec_path = arguments.output_directory / f"{stem}.spec.json"
    result_path = arguments.output_directory / f"{stem}.results.jsonl"
    checkpoint_directory = arguments.output_directory / f"{stem}.checkpoints"
    if arguments.resume:
        if result_path.exists():
            raise FileExistsError(f"final result already exists: {result_path}")
        stored_spec = json.loads(spec_path.read_text(encoding="utf-8"))
        if stored_spec != specification.to_dict():
            raise ValueError("resume specification does not match the frozen stored specification")
        if not checkpoint_directory.is_dir():
            raise FileNotFoundError(f"checkpoint directory does not exist: {checkpoint_directory}")
    else:
        with spec_path.open("x", encoding="utf-8") as output:
            json.dump(specification.to_dict(), output, indent=2, sort_keys=True)
            output.write("\n")
        checkpoint_directory.mkdir()

    expected_treatments = set(specification.treatments)

    def checkpoint_path(case_id: str) -> Path:
        rank = specification.selected_case_ids.index(case_id)
        return checkpoint_directory / f"{rank:04d}-{case_id}.jsonl"

    def load_checkpoint(case_id: str) -> list[dict[str, object]]:
        rows = [
            json.loads(line)
            for line in checkpoint_path(case_id).read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        if len(rows) != len(expected_treatments):
            raise ValueError(f"incomplete checkpoint for {case_id}")
        if {str(row.get("case_id")) for row in rows} != {case_id}:
            raise ValueError(f"checkpoint case mismatch for {case_id}")
        if {str(row.get("treatment")) for row in rows} != expected_treatments:
            raise ValueError(f"checkpoint treatment mismatch for {case_id}")
        if {
            str(row.get("experiment_sha256")) for row in rows
        } != {specification.experiment_sha256}:
            raise ValueError(f"checkpoint specification mismatch for {case_id}")
        if {int(row.get("execution_order", -1)) for row in rows} != set(
            range(len(expected_treatments))
        ):
            raise ValueError(f"checkpoint execution-order mismatch for {case_id}")
        return rows

    completed_case_ids = frozenset(
        case_id
        for case_id in specification.selected_case_ids
        if checkpoint_path(case_id).exists()
    )
    for case_id in completed_case_ids:
        load_checkpoint(case_id)

    def save_checkpoint(case_id, case_results) -> None:
        destination = checkpoint_path(case_id)
        temporary = destination.with_suffix(".tmp")
        write_results_jsonl(temporary, case_results)
        os.replace(temporary, destination)
        completed = specification.selected_case_ids.index(case_id) + 1
        print(
            f"checkpoint={completed}/{len(specification.selected_case_ids)} "
            f"case={case_id}",
            flush=True,
        )

    results = execute_cases(
        experiment_spec=specification,
        cases=cases,
        data_root=arguments.data_root,
        graphs=graphs,
        model_call=functools.partial(call_ollama_json, model_spec=model),
        completed_case_ids=completed_case_ids,
        on_case_complete=save_checkpoint,
    )
    del results
    all_rows = []
    for case_id in specification.selected_case_ids:
        all_rows.extend(load_checkpoint(case_id))
    expected_rows = len(specification.selected_case_ids) * len(specification.treatments)
    if len(all_rows) != expected_rows:
        raise RuntimeError(f"incomplete checkpoint matrix: got {len(all_rows)}, expected {expected_rows}")
    with result_path.open("x", encoding="utf-8") as output:
        for row in all_rows:
            output.write(json.dumps(row, ensure_ascii=True, allow_nan=False, separators=(",", ":"), sort_keys=True))
            output.write("\n")
    print(f"spec={spec_path}")
    print(f"results={result_path}")
    print(f"terminal_rows={len(all_rows)}")


if __name__ == "__main__":
    main()
