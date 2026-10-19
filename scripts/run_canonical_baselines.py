"""Run pinned BARO on the frozen confirmation population; no model calls."""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import inspect
import json
from pathlib import Path

import pandas as pd

from aria.benchmark.rcaeval_io import read_case_telemetry, split_metrics_at_injection
from aria.experiments.execution import case_record_from_dict
from aria.experiments.telemetry_context import (
    build_metric_context, compute_metric_deltas, filter_metric_frame,
)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def rank_services(ranks, candidates):
    """Project ranked metrics to exact service IDs, preserving upstream order."""
    services = []
    for metric in ranks:
        service, separator, indicator = metric.rpartition("_")
        if not separator or not indicator or service not in candidates:
            raise ValueError(f"unmappable upstream metric: {metric}")
        if service not in services:
            services.append(service)
    if not services:
        raise ValueError("upstream returned no rankable services")
    return services


def evaluate(frame, inject_time, dataset, candidates, algorithm):
    """Failures are terminal incorrect predictions, never dropped cases."""
    try:
        ranks = algorithm(frame.copy(deep=True), inject_time=inject_time,
                          dataset=dataset, dk_select_useful=False)["ranks"]
        services = rank_services(ranks, candidates)
        return {"status": "success", "ranked_metrics": ranks,
                "ranked_services": services, "predicted_service": services[0], "error": None}
    except Exception as error:
        return {"status": "algorithm_error", "ranked_metrics": [],
                "ranked_services": [], "predicted_service": None,
                "error": f"{type(error).__name__}: {error}"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, default=Path.cwd())
    parser.add_argument("--output-directory", type=Path, required=True)
    args = parser.parse_args()
    from RCAEval.e2e.baro import baro
    repo = args.repository.resolve()
    artifacts = repo / "experiments/artifacts"
    split_path = artifacts / "context_fidelity_split_v1.json"
    manifest_path = artifacts / "rcaeval_manifest_afeacb11.json"
    split = json.loads(split_path.read_text())
    manifest = json.loads(manifest_path.read_text())
    cases = {v["case_id"]: case_record_from_dict(v) for v in manifest["cases"]}
    ids = split["confirmatory_case_ids"]
    if len(ids) != 400 or len(set(ids)) != 400 or set(ids) & set(split["pilot_case_ids"]):
        raise ValueError("invalid frozen selection")
    graphs = {s: json.loads((artifacts / f"rcaeval_{s}_trace_topology_v2.json").read_text())
              for s in ("ob", "tt")}
    confirmation = repo / "experiments/runs/context-fidelity-confirmatory-v1"
    llm_files = sorted(confirmation.glob("*.results.jsonl"))
    if len(llm_files) != 2:
        raise ValueError("expected two frozen LLM artifacts")
    llm = {p.name: [json.loads(line) for line in p.read_text().splitlines()] for p in llm_files}
    reference = {r["case_id"]: r for r in next(iter(llm.values())) if r["treatment"] == "telemetry_only"}
    if set(reference) != set(ids):
        raise ValueError("LLM case set mismatch")
    for rows in llm.values():
        if len(rows) != 1600 or len({(r["case_id"], r["treatment"]) for r in rows}) != 1600:
            raise ValueError("incomplete LLM matrix")
        for row in rows:
            if row["telemetry_context_sha256"] != reference[row["case_id"]]["telemetry_context_sha256"]:
                raise ValueError("LLM telemetry context mismatch")
    source = Path(inspect.getsourcefile(baro))
    import RCAEval.io.time_series as preprocessing
    preprocessing_source = Path(inspect.getsourcefile(preprocessing))
    spec = {
        "purpose": "post-confirmation descriptive baseline comparison",
        "algorithm": "RCAEval.e2e.baro.baro",
        "rcaeval_version": importlib.metadata.version("RCAEval"),
        "algorithm_source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "preprocessing_source_sha256": hashlib.sha256(preprocessing_source.read_bytes()).hexdigest(),
        "runner_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "dependencies": {p: importlib.metadata.version(p) for p in ("numpy", "pandas", "scikit-learn")},
        "selected_case_ids": ids, "selection_sha256": split["confirmatory_sha256"],
        "manifest_file_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
        "split_file_sha256": hashlib.sha256(split_path.read_bytes()).hexdigest(),
        "topology_sha256": {s: g["topology_sha256"] for s, g in graphs.items()},
        "windows": {"pre_seconds": 600, "post_seconds": 600},
        "variants": ["baro_all_candidate_metrics", "baro_prompt20_metric_series"],
        "dataset_argument": "system ID ob or tt; upstream drop-constant and memory conversion enabled",
        "dk_select_useful": False,
        "fault_classification": "not supported; do not infer fault class from metric indicator",
        "comparability": "same cases, windows and candidate vocabulary; BARO receives raw series, LLM receives summaries",
        "llm_result_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in llm_files},
    }
    spec["spec_sha256"] = digest(spec)
    output = args.output_directory.resolve()
    output.mkdir(parents=True, exist_ok=False)
    (output / "spec.json").write_text(json.dumps(spec, indent=2, sort_keys=True) + "\n")
    results = []
    with (output / "results.jsonl").open("x") as destination:
        for index, case_id in enumerate(ids):
            case = cases[case_id]
            telemetry = read_case_telemetry(repo / "aria_live/data/rcaeval_parquet" / case_id, case)
            candidates = frozenset(graphs[case.system]["nodes"])
            metrics, excluded = filter_metric_frame(telemetry.metrics, candidates)
            before, after = split_metrics_at_injection(metrics, case.inject_time)
            context = build_metric_context(before, after, max_metrics=20)
            context_hash = hashlib.sha256(context.encode()).hexdigest()
            if context_hash != reference[case_id]["telemetry_context_sha256"]:
                raise ValueError(f"frozen LLM evidence mismatch: {case_id}")
            selected = [d.metric for d in compute_metric_deltas(before, after)[:20]]
            window = pd.concat([before, after])
            for variant in spec["variants"]:
                frame = window if variant == "baro_all_candidate_metrics" else window[["time", *selected]]
                row = evaluate(frame, case.inject_time, case.system, candidates, baro)
                row.update(case_id=case_id, method=variant, spec_sha256=spec["spec_sha256"],
                           case_metadata_sha256=case.metadata_sha256,
                           telemetry_context_sha256=context_hash, input_metrics=list(frame.columns[1:]),
                           excluded_metrics=list(excluded), system=case.system,
                           root_cause_service=case.root_cause_service,
                           service_correct=row["predicted_service"] == case.root_cause_service,
                           fault_type_correct=None, joint_correct=None,
                           input_sha256=hashlib.sha256(frame.to_csv(index=False).encode()).hexdigest())
                results.append(row)
                destination.write(json.dumps(row, sort_keys=True) + "\n")
            destination.flush()
            if (index + 1) % 25 == 0:
                print(f"completed={index + 1}/400", flush=True)
    lines = ["# Canonical BARO comparison", "", spec["comparability"], "",
             "BARO uses the pinned upstream algorithm with ARIA's frozen windows and vocabulary.",
             "These are adapted benchmark conditions, not a reproduction of published headline scores.",
             "The prompt20 variant shares the LLM's selected metric identities, but retains raw time series.",
             "All comparisons are descriptive and were specified after the primary results were observed.", "",
             "| Method | Correct services | Denominator | Service AC@1 | Failures |",
             "|---|---:|---:|---:|---:|"]
    groups = [(v, [r for r in results if r["method"] == v]) for v in spec["variants"]]
    for rows in llm.values():
        for treatment in ("telemetry_only", "labels_only", "faithful", "shuffled"):
            groups.append((rows[0]["model"] + ":" + treatment, [r for r in rows if r["treatment"] == treatment]))
    for name, rows in groups:
        if len(rows) != 400:
            raise ValueError(f"wrong unconditional denominator for {name}")
        correct = sum(r["service_correct"] for r in rows)
        failures = sum(r["status"] != "success" for r in rows)
        lines.append(f"| {name} | {correct} | 400 | {100 * correct / 400:.2f}% | {failures} |")
    lines += ["", "BARO predicts ranked metrics/services, not fault classes: fault and joint accuracy are unavailable.",
              "An independent published LLM framework baseline remains open; the LLM rows above are existing ARIA treatments.",
              "", f"Specification hash: `{spec['spec_sha256']}`",
              f"Result file SHA-256: `{hashlib.sha256((output / 'results.jsonl').read_bytes()).hexdigest()}`"]
    (output / "README.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
