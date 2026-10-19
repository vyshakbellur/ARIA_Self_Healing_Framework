"""Validate only the reserved development case; never score model predictions."""
import hashlib
import io
import json
import tarfile
from collections import Counter
from pathlib import Path

import pyarrow.parquet as pq

from scripts.rcabench_semantic_contracts import evaluator_services, normal_trace_graph, validate_times, windows
from scripts.rcabench_semantic_contracts import pre_fault_service_map, resolve_metric_service
from scripts.rcabench_semantic_contracts import partition_service_metrics, graph_with_metric_candidates
from scripts.rcabench_metric_values import prepare_gauge_values
from scripts.rcabench_metric_values import prepare_service_gauges
from scripts.rcabench_gauge_summary import summarize_gauges


def main():
    repo = Path(__file__).resolve().parents[1]
    root = repo / "experiments/external/rcabench-fse"
    case = "ts5-ts-order-service-stress-svfvxk"
    wanted = {"env.json", "injection.json", "normal_metrics.parquet",
              "abnormal_metrics.parquet", "normal_traces.parquet"}
    prior = json.loads((root / "content-validation-v1/validation.json").read_text())
    contents, hashes = {}, {}
    with tarfile.open(root / "rcabench-absolute_anomaly.tar.gz", "r|gz") as archive:
        for member in archive:
            parts = Path(member.name).parts
            if len(parts) != 2 or parts[0] != case or parts[1] not in wanted:
                continue
            name = parts[1]
            if not member.isfile() or name in contents:
                raise ValueError("unexpected development member")
            data = archive.extractfile(member).read()
            hashes[name] = hashlib.sha256(data).hexdigest()
            if hashes[name] != prior["cases"][case][name]["sha256"]:
                raise ValueError("development member changed since content audit")
            contents[name] = data
            if set(contents) == wanted:
                break
    if set(contents) != wanted:
        raise ValueError("missing development files")
    intervals = windows(json.loads(contents["env.json"]))
    labels = evaluator_services(json.loads(contents["injection.json"]))
    metrics = {}
    accepted_by_phase = {}
    service_sets = {}
    normal_rows = pq.read_table(io.BytesIO(contents["normal_metrics.parquet"])).to_pylist()
    mapping = pre_fault_service_map(normal_rows, intervals["normal"])
    traces = pq.read_table(io.BytesIO(contents["normal_traces.parquet"]),
                           columns=["time", "trace_id", "span_id", "parent_span_id", "service_name"])
    graph = normal_trace_graph(traces.to_pylist(), intervals["normal"])
    candidate_graph = graph_with_metric_candidates(graph, partition_service_metrics(normal_rows, mapping)["mapped"])
    candidates = frozenset(candidate_graph["nodes"])
    for phase in ("normal", "abnormal"):
        table = pq.read_table(io.BytesIO(contents[f"{phase}_metrics.parquet"]), columns=["time", "service_name"])
        count = validate_times(table["time"].to_pylist(), intervals[phase])
        names = table["service_name"].to_pylist()
        missing = sum(not isinstance(n, str) or not n for n in names)
        # Inventory missing identity explicitly; this does not authorize dropping
        # those rows from future evaluation or guessing pod-name suffixes.
        service_sets[phase] = {n for n in names if isinstance(n, str) and n}
        metrics[phase] = {"rows": count, "services": len(service_sets[phase]),
                          "rows_without_explicit_service_name": missing}
        rows = normal_rows if phase == "normal" else pq.read_table(io.BytesIO(contents[f"{phase}_metrics.parquet"])).to_pylist()
        resolutions = [resolve_metric_service(row, mapping) for row in rows]
        combined = prepare_service_gauges(rows, mapping, intervals[phase], candidates=candidates)
        accepted_by_phase[phase] = combined["accepted"]
        metrics[phase]["combined_contract"] = {
            "accepted_observations": len(combined["accepted"]),
            "accepted_original_rows": sum(len(g["original_rows"]) for g in combined["accepted"]),
            "audit_original_rows_by_reason": dict(Counter({reason: sum(len(g["rows"]) for g in combined["audit_only"] if g["status"] == reason) for reason in {g["status"] for g in combined["audit_only"]}})),
            "original_rows_accounted_for": combined["original_rows_accounted_for"],
        }
        values = prepare_gauge_values(rows)
        value_original_count = sum(len(v["original_rows"]) for v in values["accepted"]) + sum(len(v["rows"]) for v in values["audit_only"])
        assert value_original_count == len(rows)
        metrics[phase]["value_contract"] = {
            "accepted_observations": len(values["accepted"]),
            "identical_extra_rows": sum(v["identical_repeat_count"] for v in values["accepted"]),
            "audit_group_counts": dict(Counter(v["status"] for v in values["audit_only"])),
            "audit_original_rows": sum(len(v["rows"]) for v in values["audit_only"]),
            "original_rows_accounted_for": value_original_count,
        }
        partition = partition_service_metrics(rows, mapping)
        assert len(partition["mapped"]) + len(partition["audit_only"]) == len(rows)
        metrics[phase]["mapped_input_rows"] = len(partition["mapped"])
        metrics[phase]["audit_only_rows"] = len(partition["audit_only"])
        metrics[phase]["identity_status_counts"] = dict(Counter(r["status"] for r in resolutions))
        metrics[phase]["unresolved_metric_counts"] = dict(Counter(row["metric"] for row, result in zip(rows, resolutions) if result["status"] == "unresolved"))
    summary = summarize_gauges(accepted_by_phase["normal"], accepted_by_phase["abnormal"], max_metrics=20)
    report = {"state": "development_preprocessing_complete_population_pending", "case_id": case,
              "evaluation_ready": False, "evaluation_results": False,
              "summary_contract": {k: v for k, v in summary.items() if k != "selected"},
              "selected_metric_count": len(summary["selected"]),
              "member_sha256": hashes, "metrics": metrics,
              "graph": {k: v for k, v in graph.items() if k not in ("nodes", "edges")},
              "graph_nodes": len(graph["nodes"]), "graph_edges": len(graph["edges"]),
              "candidate_graph_nodes": len(candidate_graph["nodes"]),
              "candidate_graph_edges_unchanged": candidate_graph["edges"] == graph["edges"],
              "normal_metric_services_absent_from_traces": len(service_sets["normal"] - set(graph["nodes"])),
              "evaluator_label_count": len(labels),
              "evaluator_labels_in_normal_metrics": set(labels) <= service_sets["normal"],
              "evaluator_labels_in_trace_nodes": set(labels) <= set(graph["nodes"]),
              "limitations": "Only reserved development case. No full-population eligibility, metric adapter, frozen split, or model evaluation. No ground-truth values serialized."}
    output = root / "development-contracts-v6"
    output.mkdir(exist_ok=False)
    for source in (Path(__file__), repo / "scripts/rcabench_semantic_contracts.py", repo / "scripts/rcabench_metric_values.py", repo / "scripts/rcabench_gauge_summary.py"):
        (output / source.name).write_text(source.read_text())
    (output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    (output / "gauge-summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
