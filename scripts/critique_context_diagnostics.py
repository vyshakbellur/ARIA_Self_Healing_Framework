"""Post-confirmation descriptive checks; no new inference or primary tests."""
import hashlib
import json
from pathlib import Path
from statistics import median

from aria.experiments.context_treatments import build_topology_context, graph_sha256


def sha(data):
    return hashlib.sha256(data).hexdigest()


def edge_changes(faithful, shuffled, nodes):
    faithful, shuffled = set(faithful), set(shuffled)
    return {"edge_count": len(faithful), "retained_edges": len(faithful & shuffled),
            "replaced_edges": len(faithful - shuffled),
            "unchanged_incident_edge_neighborhoods": sorted(
                n for n in nodes if {e for e in faithful if n in e} == {e for e in shuffled if n in e})}


def main():
    repo = Path(__file__).resolve().parents[1]
    run = repo / "experiments/runs/context-fidelity-confirmatory-v1"
    inputs = {}

    def load(path):
        data = path.read_bytes()
        inputs[str(path.relative_to(repo))] = sha(data)
        return data

    manifest = json.loads(load(repo / "experiments/artifacts/rcaeval_manifest_afeacb11.json"))
    metadata = {c["case_id"]: c for c in manifest["cases"]}
    primary = json.loads(load(run / "confirmatory-analysis.json"))
    graphs, contexts, graph_reports = {}, {}, {}
    for system in ("ob", "tt"):
        topology = json.loads(load(repo / f"experiments/artifacts/rcaeval_{system}_trace_topology_v2.json"))
        graph = {n: {"calls": [e["callee"] for e in topology["edges"] if e["caller"] == n]}
                 for n in topology["nodes"]}
        graphs[system] = graph
        contexts[system] = {t: build_topology_context(graph, t, seed=11)
                            for t in ("faithful", "shuffled", "labels_only", "telemetry_only")}
        graph_reports[system] = {**edge_changes(contexts[system]["faithful"].edges,
                                               contexts[system]["shuffled"].edges, topology["nodes"]),
                                 "candidate_nodes": len(topology["nodes"]),
                                 "trace_observed_nodes": len(topology["trace_observed_nodes"])}
    reports = {}
    for model, analysis in primary["models"].items():
        data = load(run / analysis["result_file"])
        if sha(data) != analysis["result_file_sha256"]:
            raise ValueError("primary results differ from frozen analysis")
        rows = [json.loads(line) for line in data.splitlines()]
        paired = {(r["case_id"], r["treatment"]): r for r in rows}
        if len(rows) != 1600 or len(paired) != 1600:
            raise ValueError("incomplete primary matrix")
        for row in rows:
            system = metadata[row["case_id"]]["system"]
            context = contexts[system][row["treatment"]]
            if row["graph_sha256"] != graph_sha256(graphs[system]):
                raise ValueError("graph differs from executed treatment")
            if row["context_sha256"] != sha(context.render().encode()):
                raise ValueError("context reconstruction mismatch")
        model_report = {}
        for system in ("ob", "tt"):
            ids = sorted({r["case_id"] for r in rows if metadata[r["case_id"]]["system"] == system})
            unchanged = set(graph_reports[system]["unchanged_incident_edge_neighborhoods"])
            system_report = {"case_count": len(ids),
                             "cases_with_unchanged_root_incident_edges": sum(metadata[c]["root_cause_service"] in unchanged for c in ids),
                             "comparisons": {}}
            for control in ("labels_only", "shuffled"):
                pairs = [(paired[c, "faithful"], paired[c, control]) for c in ids]
                token_deltas = [a["prompt_tokens"] - b["prompt_tokens"] for a, b in pairs
                                if a["prompt_tokens"] is not None and b["prompt_tokens"] is not None]
                both_valid = [(a, b) for a, b in pairs if a["status"] == b["status"] == "success"]
                system_report["comparisons"][control] = {
                    "faithful_correct": sum(a["service_correct"] for a, b in pairs),
                    "control_correct": sum(b["service_correct"] for a, b in pairs),
                    "difference_pp": 100 * sum(int(a["service_correct"]) - int(b["service_correct"]) for a, b in pairs) / len(pairs),
                    "both_success_pairs": len(both_valid),
                    "service_prediction_disagreements_both_success": sum(a["predicted_service"] != b["predicted_service"] for a, b in both_valid),
                    "prompt_token_delta_pairs": len(token_deltas),
                    "prompt_token_delta_min_median_max": [min(token_deltas), median(token_deltas), max(token_deltas)] if token_deltas else None}
            model_report[system] = system_report
        reports[model] = model_report
    output = repo / "experiments/runs/critique-context-diagnostics-v1"
    output.mkdir(exist_ok=False)
    report = {"analysis_kind": "post-confirmation descriptive diagnostic; no new hypothesis tests",
              "treatment_seed": 11, "graphs": graph_reports, "models": reports,
              "input_sha256": inputs, "source_sha256": sha(Path(__file__).read_bytes()),
              "interpretation": "Unchanged incident edges do not imply unchanged multi-hop paths. Prediction disagreement is not evidence of faithful reasoning. System effects are exploratory."}
    report["report_sha256"] = sha(json.dumps(report, sort_keys=True, separators=(",", ":")).encode())
    (output / "diagnostic_source.py").write_bytes(Path(__file__).read_bytes())
    (output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
