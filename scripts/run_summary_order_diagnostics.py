"""Frozen post-confirmation summary baseline and selection/order factorial."""
import hashlib
import importlib.metadata
import inspect
import json
import math
import os
from pathlib import Path
import re
from datetime import UTC, datetime

import pandas as pd

from aria.benchmark.rcaeval_io import read_case_telemetry, split_metrics_at_injection
from aria.experiments.execution import case_record_from_dict
from aria.experiments.telemetry_context import build_metric_context, compute_metric_deltas, filter_metric_frame
from scripts.run_canonical_baselines import evaluate, digest
from scripts.evaluate_readiness import paired, adjust, cluster_effect

METHODS = ("all_original", "all_ranked", "selected_original", "selected_ranked")
LINE = re.compile(r"^([^:\s]+): pre_median=([^,]+), post_median=([^,]+), delta=([^,]+), robust_effect=([^,]+)$")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verify_metadata_hashes(spec, manifest_hash, split_hash):
    payload = {k:v for k,v in spec.items() if k != "spec_sha256"}
    if digest(payload) != spec["spec_sha256"]:
        raise ValueError("archived BARO spec hash mismatch")
    if manifest_hash != spec["manifest_file_sha256"] or split_hash != spec["split_file_sha256"]:
        raise ValueError("frozen population metadata changed")


def summary_from_row(row):
    prompt = row["prompt"]
    if sha(prompt.encode()) != row["prompt_sha256"]:
        raise ValueError("prompt hash mismatch")
    start, end = "## Telemetry evidence\n", "\n\n## Architecture context"
    if prompt.count(start) != 1 or prompt.count(end) != 1:
        raise ValueError("ambiguous evidence delimiters")
    summary = prompt.split(start)[1].split(end)[0]
    if sha(summary.encode()) != row["telemetry_context_sha256"]:
        raise ValueError("summary hash mismatch")
    return summary


def predict_summary(summary):
    """Only summary text enters the predictor; labels belong to the evaluator."""
    try:
        parsed = []
        for line in summary.splitlines():
            match = LINE.fullmatch(line)
            if match is None:
                raise ValueError("malformed metric line")
            metric, *numbers = match.groups()
            values = list(map(float, numbers))
            if not all(math.isfinite(v) for v in values) or values[-1] < 0:
                raise ValueError("invalid numeric summary")
            service, sep, indicator = metric.rpartition("_")
            if not service or not sep or not indicator:
                raise ValueError("unmappable metric identity")
            parsed.append((metric, service, values[-1]))
        if not parsed or len({x[0] for x in parsed}) != len(parsed):
            raise ValueError("empty or duplicate metric summary")
        if any(a[2] < b[2] for a, b in zip(parsed, parsed[1:])):
            raise ValueError("summary not in descending displayed-effect order")
        return {"status": "success", "predicted_service": parsed[0][1],
                "selected_metric": parsed[0][0],
                "displayed_top_effect_ties": sum(x[2] == parsed[0][2] for x in parsed), "error": None}
    except (ValueError, TypeError) as error:
        return {"status": "parse_error", "predicted_service": None, "error": str(error)}


def factorial_frames(window, ranked):
    original = [c for c in window.columns if c != "time"]
    if len(ranked) != len(set(ranked)) or not set(ranked) <= set(original):
        raise ValueError("invalid ranked metric identities")
    selected = ranked[:20]
    selected_set = set(selected)
    orders = {"all_original": original,
              "all_ranked": ranked + [c for c in original if c not in set(ranked)],
              "selected_original": [c for c in original if c in selected_set],
              "selected_ranked": selected}
    return {name: window[["time", *columns]].copy() for name, columns in orders.items()}


def baro_tie_audit(frame, inject_time, dataset, algorithm, expected_ranks):
    """Audit the pinned BARO max robust-scaled score, without changing ranking.

    Reuse upstream preprocessing; assert the reconstructed stable ordering is
    identical to its actual return before reporting exact floating-point ties.
    """
    from sklearn.preprocessing import RobustScaler
    preprocess = algorithm.__globals__["preprocess"]
    normal = preprocess(data=frame[frame["time"] < inject_time].copy(), dataset=dataset, dk_select_useful=False)
    abnormal = preprocess(data=frame[frame["time"] >= inject_time].copy(), dataset=dataset, dk_select_useful=False)
    scores = []
    for col in normal.columns:
        if col in abnormal.columns:
            scaler = RobustScaler().fit(normal[col].to_numpy().reshape(-1, 1))
            score = float(max(scaler.transform(abnormal[col].to_numpy().reshape(-1, 1))[:, 0]))
            scores.append((col, score))
    scores.sort(key=lambda item: item[1], reverse=True)
    if [m for m, _ in scores] != expected_ranks:
        raise ValueError("BARO tie audit differs from upstream ranking")
    finite_top = math.isfinite(scores[0][1])
    top = [m for m, score in scores if score == scores[0][1]] if finite_top else []
    return {"top_score": scores[0][1] if finite_top else None,
            "top_score_kind": "finite" if finite_top else str(scores[0][1]),
            "top_ties_identifiable": finite_top,
            "nonfinite_score_metrics": [{"metric": m, "score_kind": str(score)} for m, score in scores if not math.isfinite(score)],
            "top_tied_metrics": top, "top_tied_services": sorted({m.rpartition("_")[0] for m in top})}


def write_json(path, value):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")
    os.replace(temp, path)


def main():
    from RCAEval.e2e.baro import baro
    import RCAEval.io.time_series as preprocessing
    repo = Path(__file__).resolve().parents[1]
    runs = repo / "experiments/runs"
    inputs = {}

    def read(path):
        data = path.read_bytes()
        inputs[str(path.relative_to(repo))] = sha(data)
        return data

    split = json.loads(read(repo / "experiments/artifacts/context_fidelity_split_v1.json"))
    manifest = json.loads(read(repo / "experiments/artifacts/rcaeval_manifest_afeacb11.json"))
    ids = split["confirmatory_case_ids"]
    if len(ids) != 400 or len(set(ids)) != 400:
        raise ValueError("wrong incident population")
    cases = {c["case_id"]: case_record_from_dict(c) for c in manifest["cases"]}
    clusters = {c: cases[c].system + ":" + cases[c].root_cause_service for c in ids}
    analysis = json.loads(read(runs / "readiness-evaluation-v3/analysis.json"))
    claimed = analysis.pop("analysis_sha256")
    if digest(analysis) != claimed:
        raise ValueError("prior analysis hash mismatch")
    llms = {}
    for relative, expected in analysis["input_sha256"].items():
        data = read(repo / relative)
        if sha(data) != expected:
            raise ValueError("archived result hash mismatch")
        rows = [json.loads(line) for line in data.splitlines()]
        if "canonical-baro" not in relative:
            if len(rows) != 1600 or {(r["case_id"], r["treatment"]) for r in rows} != {(c, t) for c in ids for t in ("faithful", "shuffled", "labels_only", "telemetry_only")}:
                raise ValueError("incomplete LLM matrix")
            llms[rows[0]["model"]] = rows
    if set(llms) != {"gemma3:4b", "gemma3:12b", "qwen3:8b"}:
        raise ValueError("wrong model set")
    reference = {r["case_id"]: r for r in llms["gemma3:4b"] if r["treatment"] == "telemetry_only"}
    summaries = {c: summary_from_row(reference[c]) for c in ids}
    for rows in llms.values():
        for row in rows:
            if summary_from_row(row) != summaries[row["case_id"]]:
                raise ValueError("cross-treatment/model evidence mismatch")
    old = [json.loads(line) for line in read(runs / "canonical-baro-v1/results.jsonl").splitlines()]
    old = {(r["case_id"], r["method"]): r for r in old}
    old_spec = json.loads(read(runs / "canonical-baro-v1/spec.json"))
    verify_metadata_hashes(old_spec, inputs["experiments/artifacts/rcaeval_manifest_afeacb11.json"],
                           inputs["experiments/artifacts/context_fidelity_split_v1.json"])
    for rows in [*llms.values(), list(old.values())]:
        for row in rows:
            case = cases[row["case_id"]]
            if row["case_metadata_sha256"] != case.metadata_sha256:
                raise ValueError("archived case metadata reference mismatch")
            if row["service_correct"] != (row["status"] == "success" and row["predicted_service"] == case.root_cause_service):
                raise ValueError("archived correctness mismatch")
    if any(r["spec_sha256"] != old_spec["spec_sha256"] for r in old.values()):
        raise ValueError("archived BARO row spec mismatch")
    upstream = {"algorithm_source_sha256": sha(Path(inspect.getsourcefile(baro)).read_bytes()),
                "preprocessing_source_sha256": sha(Path(inspect.getsourcefile(preprocessing)).read_bytes())}
    if any(old_spec[k] != v for k, v in upstream.items()):
        raise ValueError("upstream implementation changed")
    dependencies = {p: importlib.metadata.version(p) for p in ("numpy", "pandas", "scikit-learn")}
    if dependencies != old_spec["dependencies"] or importlib.metadata.version("RCAEval") != old_spec["rcaeval_version"]:
        raise ValueError("baseline environment changed")
    graphs = {s: json.loads(read(repo / f"experiments/artifacts/rcaeval_{s}_trace_topology_v2.json")) for s in ("ob", "tt")}
    for system, graph in graphs.items():
        payload = {k:v for k,v in graph.items() if k != "topology_sha256"}
        if digest(payload) != old_spec["topology_sha256"][system]:
            raise ValueError("frozen topology changed")
    protocol = repo / "docs/experiments/summary-order-protocol-v2.md"
    read(protocol)
    original_protocol = repo / "docs/experiments/summary-order-protocol-v1.md"
    read(original_protocol)
    partial = [json.loads(line) for line in read(runs / "summary-order-diagnostics-v1/results.jsonl").splitlines()]
    partial_map = {(r["case_id"], r["method"]):r for r in partial}
    source_files = [Path(__file__), repo / "scripts/run_canonical_baselines.py", repo / "scripts/evaluate_readiness.py",
                    repo / "aria/experiments/analysis.py", repo / "aria/experiments/telemetry_context.py", repo / "aria/benchmark/rcaeval_io.py"]
    for path in source_files:
        read(path)
    out = runs / "summary-order-diagnostics-v2"
    out.mkdir(exist_ok=False)
    (out / "sources").mkdir()
    for path in source_files:
        (out / "sources" / path.name).write_bytes(path.read_bytes())
    (out / "protocol.md").write_bytes(protocol.read_bytes())
    (out / "original-protocol-v1.md").write_bytes(original_protocol.read_bytes())
    spec = {"purpose": "post-confirmation exploratory diagnostics", "selected_case_ids": ids,
            "methods": ["summary_first", *METHODS], "input_sha256": inputs,
            "dependencies": dependencies, **upstream, "created_at": datetime.now(UTC).isoformat()}
    spec["spec_sha256"] = digest(spec)
    write_json(out / "spec.json", spec)
    status = {"state": "running", "completed_cases": 0, "expected_cases": 400, "pid": os.getpid()}
    write_json(out / "status.json", status)
    results = []
    try:
        with (out / "results.jsonl").open("x") as stream:
            for case_id in ids:
                case = cases[case_id]
                telemetry = read_case_telemetry(repo / "aria_live/data/rcaeval_parquet" / case_id, case)
                candidates = frozenset(graphs[case.system]["nodes"])
                metrics, _ = filter_metric_frame(telemetry.metrics, candidates)
                before, after = split_metrics_at_injection(metrics, case.inject_time)
                if build_metric_context(before, after, max_metrics=20) != summaries[case_id]:
                    raise ValueError("recomputed summary mismatch")
                frames = factorial_frames(pd.concat([before, after]), [d.metric for d in compute_metric_deltas(before, after)])
                predictions = {"summary_first": predict_summary(summaries[case_id])}
                for method, frame in frames.items():
                    result = evaluate(frame, case.inject_time, case.system, candidates, baro)
                    if result["status"] == "success":
                        result["tie_audit"] = baro_tie_audit(frame, case.inject_time, case.system, baro, result["ranked_metrics"])
                    result["input_sha256"] = sha(frame.to_csv(index=False).encode())
                    result["input_metrics"] = list(frame.columns[1:])
                    if method in ("all_original", "selected_ranked"):
                        old_name = "baro_all_candidate_metrics" if method == "all_original" else "baro_prompt20_metric_series"
                        prior = old[case_id, old_name]
                        for key in ("input_sha256", "status", "predicted_service", "ranked_metrics"):
                            if result[key] != prior[key]:
                                raise ValueError(f"archived BARO reproduction mismatch: {case_id}/{method}/{key}")
                        result["archived_reproduction_verified"] = True
                    predictions[method] = result
                for method, result in predictions.items():
                    result.update(case_id=case_id, method=method, system=case.system,
                                  service_correct=result["status"] == "success" and result["predicted_service"] == case.root_cause_service,
                                  telemetry_context_sha256=sha(summaries[case_id].encode()), spec_sha256=spec["spec_sha256"])
                    if (case_id, method) in partial_map:
                        previous = partial_map[case_id, method]
                        for key in ("status", "predicted_service", "service_correct", "ranked_metrics", "input_sha256", "telemetry_context_sha256"):
                            if result.get(key) != previous.get(key):
                                raise ValueError("saved v1 prediction changed")
                    results.append(result)
                    stream.write(json.dumps(result, sort_keys=True, allow_nan=False) + "\n")
                stream.flush()
                status["completed_cases"] += 1
                write_json(out / "status.json", status)
                if status["completed_cases"] % 25 == 0:
                    print(f"completed={status['completed_cases']}/400", flush=True)
        if len(results) != 2000 or len({(r["case_id"], r["method"]) for r in results}) != 2000:
            raise ValueError("incomplete diagnostic matrix")
        outcomes = {m: {r["case_id"]: r["service_correct"] for r in results if r["method"] == m} for m in spec["methods"]}
        llm_comparisons = {}
        for model, rows in llms.items():
            for treatment in ("telemetry_only", "labels_only", "faithful", "shuffled"):
                selected = [r for r in rows if r["treatment"] == treatment]
                llm_comparisons[model + ":" + treatment] = paired({r["case_id"]: r["service_correct"] for r in selected}, outcomes["summary_first"], clusters)
        adjust(llm_comparisons)
        contrasts = [("all_ranked", "all_original"), ("selected_ranked", "selected_original"),
                     ("selected_original", "all_original"), ("selected_ranked", "all_ranked")]
        comparisons = {}
        prediction_maps = {m: {r["case_id"]: r["predicted_service"] for r in results if r["method"] == m} for m in METHODS}
        for left, right in contrasts:
            effect = paired(outcomes[left], outcomes[right], clusters)
            effect["prediction_changes"] = sum(prediction_maps[left][c] != prediction_maps[right][c] for c in ids)
            comparisons[left + "-minus-" + right] = effect
        adjust(comparisons)
        interaction = cluster_effect({c: int(outcomes["selected_ranked"][c]) - int(outcomes["selected_original"][c]) - int(outcomes["all_ranked"][c]) + int(outcomes["all_original"][c]) for c in ids}, clusters)
        report = {"spec_sha256": spec["spec_sha256"], "result_sha256": sha((out / "results.jsonl").read_bytes()),
                  "accuracies": {m: {"correct": sum(outcomes[m].values()), "total":400,
                                       "failures": sum(r["status"] != "success" for r in results if r["method"] == m),
                                       "by_system": {s: {"correct":sum(r["service_correct"] for r in results if r["method"] == m and r["system"] == s), "total":sum(r["method"] == m and r["system"] == s for r in results)} for s in ("ob", "tt")}}
                                 for m in spec["methods"]},
                  "summary_displayed_top_tie_cases": sum(r.get("displayed_top_effect_ties", 0) > 1 for r in results if r["method"] == "summary_first"),
                  "baro_cross_service_top_tie_cases": {m:sum(len(r.get("tie_audit", {}).get("top_tied_services", [])) > 1 for r in results if r["method"] == m) for m in METHODS},
                  "baro_nonfinite_score_cases": {m:sum(bool(r.get("tie_audit", {}).get("nonfinite_score_metrics", [])) for r in results if r["method"] == m) for m in METHODS},
                  "partial_v1_rows_reproduced": len(partial_map),
                  "llm_minus_summary": llm_comparisons, "baro_contrasts": comparisons, "selection_order_interaction": interaction,
                  "archived_baro_reproductions_verified": sum(r.get("archived_reproduction_verified", False) for r in results),
                  "multiplicity": "12 LLM contrasts Holm;4 BARO contrasts Holm;1 separate exploratory interaction"}
        report["analysis_sha256"] = digest(report)
        write_json(out / "analysis.json", report)
        lines = ["# Matched-summary and BARO order diagnostics", "", "Post-confirmation; 400 incidents, no new LLM calls. Failures are incorrect.", "",
                 "| Method | Correct / total | AC@1 | Failures |", "|---|---:|---:|---:|"]
        for m, v in report["accuracies"].items():
            lines.append(f"| {m} | {v['correct']}/400 | {v['correct']/4:.2f}% | {v['failures']} |")
        for title, family in (("BARO contrasts", comparisons), ("LLM minus summary_first", llm_comparisons)):
            lines += ["", "## " + title, "", "| Contrast | Difference pp | 95% cluster CI | Holm p |", "|---|---:|---|---:|"]
            for name, v in family.items():
                lines.append(f"| {name} | {v['difference_pp']:+.2f} | [{v['ci_low_pp']:+.2f}, {v['ci_high_pp']:+.2f}] | {v['holm_p']:.4f} |")
        lines += ["", f"Selection-by-order interaction: {interaction['difference_pp']:+.2f} pp; 95% cluster CI [{interaction['ci_low_pp']:+.2f}, {interaction['ci_high_pp']:+.2f}]; unadjusted exploratory cluster p={interaction['cluster_sign_flip_p']:.4f}.",
                  "", "800 archived BARO predictions and input hashes reproduced. Per-system counts, prediction changes, displayed ties and paired counts are in analysis.json.",
                  "12 system/root-service clusters; uncertainty is conditional on this clustering. Neither nonsignificance nor strong heuristic performance proves topology irrelevant or identifies LLM reasoning."]
        (out / "README.md").write_text("\n".join(lines) + "\n")
        status.update(state="complete", finished_at=datetime.now(UTC).isoformat(), terminal_rows=len(results))
    except Exception as error:
        status.update(state="failed", error=f"{type(error).__name__}: {error}")
        raise
    finally:
        write_json(out / "status.json", status)
    print(out, flush=True)


if __name__ == "__main__":
    main()
