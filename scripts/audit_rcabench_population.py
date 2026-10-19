"""Stream a semantic audit of every case, without inference or case selection."""
import argparse
import hashlib
import io
import json
import os
import tarfile
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

import pyarrow.parquet as pq

from scripts.rcabench_semantic_contracts import (
    evaluator_services, graph_with_metric_candidates, normal_trace_graph,
    partition_service_metrics, pre_fault_service_map, windows,
    partition_end_boundary, exact_trace_duplicates,
)
from scripts.rcabench_metric_values import prepare_service_gauges
from scripts.rcabench_gauge_summary import summarize_gauges

REQUIRED = frozenset({"env.json", "injection.json", "normal_metrics.parquet",
                      "abnormal_metrics.parquet", "normal_traces.parquet"})
DEVELOPMENT = "ts5-ts-order-service-stress-svfvxk"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def audit_case(contents):
    if set(contents) != REQUIRED:
        raise ValueError("missing required semantic inputs")
    bounds = windows(json.loads(contents["env.json"]))
    labels = evaluator_services(json.loads(contents["injection.json"]))
    normal_partition = partition_end_boundary(
        pq.read_table(io.BytesIO(contents["normal_metrics.parquet"])).to_pylist(), bounds["normal"])
    normal = normal_partition["inside"]
    mapping = pre_fault_service_map(normal, bounds["normal"])
    # All exported fields are required to distinguish exact repeats from conflicts.
    trace_partition = partition_end_boundary(
        pq.read_table(io.BytesIO(contents["normal_traces.parquet"])).to_pylist(), bounds["normal"])
    traces = exact_trace_duplicates(trace_partition["inside"])
    graph = normal_trace_graph(traces["unique"], bounds["normal"])
    graph = graph_with_metric_candidates(graph, partition_service_metrics(normal, mapping)["mapped"])
    candidates = frozenset(graph["nodes"])
    accepted, coverage = {}, {}
    for phase in ("normal", "abnormal"):
        partition = normal_partition if phase == "normal" else partition_end_boundary(
            pq.read_table(io.BytesIO(contents["abnormal_metrics.parquet"])).to_pylist(), bounds[phase])
        rows = partition["inside"]
        result = prepare_service_gauges(rows, mapping, bounds[phase], candidates=candidates)
        accepted[phase] = result["accepted"]
        counts = Counter()
        for group in result["audit_only"]:
            counts[group["status"]] += len(group["rows"])
        counts["exact_end_boundary"] += len(partition["exact_end_audit"])
        accounted = result["original_rows_accounted_for"] + len(partition["exact_end_audit"])
        if accounted != partition["original_rows"]:
            raise ValueError("metric row conservation failed")
        coverage[phase] = {"rows": partition["original_rows"], "inside_rows": len(rows),
                           "accepted_observations": len(result["accepted"]),
                           "accepted_original_rows": sum(len(g["original_rows"]) for g in result["accepted"]),
                           "audit_rows_by_reason": dict(counts),
                           "accounted_original_rows": accounted}
    summary = summarize_gauges(accepted["normal"], accepted["abnormal"], max_metrics=20)
    trace_coverage = {"rows": trace_partition["original_rows"],
                      "inside_rows": traces["original_rows"], "unique_span_rows": graph["span_rows"],
                      "exact_end_boundary_rows": len(trace_partition["exact_end_audit"]),
                      "exact_duplicate_extra_rows": traces["duplicate_extra_rows"],
                      "duplicate_groups": traces["duplicate_groups"],
                      "unique_root_span_rows": graph["root_span_rows"]}
    if trace_coverage["rows"] != (trace_coverage["exact_end_boundary_rows"] +
                                  trace_coverage["unique_span_rows"] + trace_coverage["exact_duplicate_extra_rows"]):
        raise ValueError("trace row conservation failed")
    return {"state": "contracts_passed", "coverage": coverage, "trace_coverage": trace_coverage,
            "candidate_count": len(candidates), "trace_edges": len(graph["edges"]),
            "untraced_metric_candidates": len(graph["metric_candidates_without_observed_trace_node"]),
            "unresolved_trace_parents": graph["unresolved_parent_rows"],
            "evaluator_label_count": len(labels), "labels_within_candidates": set(labels) <= candidates,
            "comparable_series": summary["comparable_series"], "selected_count": len(summary["selected"]),
            "normal_only_series_count": len(summary["normal_only_series"]),
            "abnormal_only_series_count": len(summary["abnormal_only_series"]),
            "summary_sha256": sha(json.dumps(summary, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()),
            "evaluation_ready": False}


def safe_audit_case(contents):
    try:
        return audit_case(contents)
    except Exception as error:
        # Record failure without serializing potentially label-bearing raw values.
        return {"state": "contract_error", "error_type": type(error).__name__,
                "error": str(error)[:400], "evaluation_ready": False}


def atomic_json(path, value):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    os.replace(temp, path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--development-only", action="store_true")
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[1]
    root = repo / "experiments/external/rcabench-fse"
    prior = json.loads((root / "content-validation-v1/validation.json").read_text())
    expected = {DEVELOPMENT} if args.development_only else set(prior["cases"])
    output = root / ("population-semantic-smoke-v2" if args.development_only else "population-semantic-v2")
    output.mkdir(exist_ok=False)
    (output / "cases").mkdir()
    source_hashes = {}
    for name in ("audit_rcabench_population.py", "rcabench_semantic_contracts.py", "rcabench_metric_values.py", "rcabench_gauge_summary.py"):
        data = (repo / "scripts" / name).read_bytes()
        (output / name).write_bytes(data)
        source_hashes[name] = sha(data)
    state = {"state": "running", "expected_cases": len(expected), "completed_cases": 0,
             "started_at": datetime.now(UTC).isoformat(), "pid": os.getpid(),
             "source_sha256": source_hashes, "prior_validation_sha256": prior["validation_sha256"],
             "evaluation_results": False, "status_counts": {},
             "preprocessing_policy": "half-open-exact-end-audit_full-field-exact-span-dedup/v2"}
    atomic_json(output / "status.json", state)
    done, counts = set(), Counter()

    def finish(case, contents):
        result = safe_audit_case(contents)
        result.update(case_id=case, member_sha256={n: sha(d) for n, d in contents.items()})
        atomic_json(output / "cases" / f"{case}.json", result)
        done.add(case)
        counts[result["state"]] += 1
        state.update(completed_cases=len(done), status_counts=dict(counts), updated_at=datetime.now(UTC).isoformat())
        atomic_json(output / "status.json", state)

    try:
        active, contents = None, {}
        with tarfile.open(root / "rcabench-absolute_anomaly.tar.gz", "r|gz") as archive:
            for member in archive:
                if member.isdir():
                    continue
                parts = Path(member.name).parts
                if len(parts) != 2 or not member.isfile():
                    raise ValueError("unexpected archive layout")
                case, name = parts
                if case not in prior["cases"]:
                    raise ValueError("unindexed case")
                if case not in expected:
                    continue
                if active is not None and case != active:
                    finish(active, contents)
                    if args.development_only:
                        break
                    contents = {}
                if case in done:
                    raise ValueError("noncontiguous case layout")
                active = case
                if name in REQUIRED:
                    if name in contents:
                        raise ValueError("duplicate member")
                    data = archive.extractfile(member).read()
                    if sha(data) != prior["cases"][case][name]["sha256"]:
                        raise ValueError("member differs from verified content audit")
                    contents[name] = data
                    if args.development_only and set(contents) == REQUIRED:
                        finish(case, contents)
                        active = None
                        break
            if active is not None:
                finish(active, contents)
        if done != expected:
            raise ValueError("incomplete population")
        state.update(state="complete", finished_at=datetime.now(UTC).isoformat())
    except Exception as error:
        state.update(state="failed", error=f"{type(error).__name__}: {error}", finished_at=datetime.now(UTC).isoformat())
        raise
    finally:
        atomic_json(output / "status.json", state)


if __name__ == "__main__":
    main()
