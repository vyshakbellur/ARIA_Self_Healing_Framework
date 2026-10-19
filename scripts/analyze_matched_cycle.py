"""Generate the development cycle table from independently reconstructed runs."""
import argparse
import hashlib
import json
from pathlib import Path

from scripts.analyze_acquisition_comparison import analyze
from scripts.analyze_incident_replay import verify_hashes
from scripts.prepare_matched_controls import observable, project


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--collection", type=Path, required=True)
    parser.add_argument("--runs", type=Path, nargs="+", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    freeze = json.loads((args.collection / "input-freeze.json").read_text())
    verify_hashes(args.collection, freeze["artifacts"])
    collection_spec = json.loads((args.collection / "spec.json").read_text())
    verify_hashes(args.collection / "sources", collection_spec["source_hashes"])
    packets = {}
    for case in ("case-06", "case-07"):
        folder = args.collection / case
        raw = json.loads((folder / "raw-full-context.packet.json").read_text())
        packet = json.loads((folder / "full_context.packet.json").read_text())
        if project(raw) != packet:
            raise ValueError("projection does not reconstruct")
        packets[case] = packet
    if observable(packets["case-06"]) != observable(packets["case-07"]):
        raise ValueError("matched functional observations differ")
    reports, source_hashes = [], {}
    table = ["# Matched-control experiment cycle", "",
             "Development only. Rejected diagnoses remain in every denominator.", "",
             "| Run | Policy | Accepted | Correct origin | Causal commit hits | Model tool requests |",
             "|---|---|---:|---:|---:|---:|"]
    for run in args.runs:
        result = analyze(run)
        spec = json.loads((run / "spec.json").read_text())
        calls = json.loads((run / "calls.json").read_text())
        if set(spec["packets"]) == set(packets):
            for case in packets:
                expected = hashlib.sha256((args.collection / case / "full_context.packet.json").read_bytes()).hexdigest()
                if spec["original_packet_hashes"][case] != expected:
                    raise ValueError("evaluation input differs from frozen matched packet")
            initial = [next(c["request"] for c in calls if c["case"] == case and
                            c["acquisition"] == "model_selected") for case in packets]
            if initial[0] != initial[1]:
                raise ValueError("model-selected starting requests not matched")
        reports.append({"run": str(run), "analysis": result})
        for r in result["summary"]:
            table.append(f"| {run.name} | {r['policy']} | {r['accepted']}/{r['cases']} | "
                         f"{r['origin_correct']}/{r['cases']} | {r['causal_commit_hits']}/{r['causal_cases']} | "
                         f"{r['model_tool_requests']} |")
        for name in ("spec.json", "results.json", "calls.json", "status.json"):
            source_hashes[str(run / name)] = hashlib.sha256((run / name).read_bytes()).hexdigest()
    table += ["", "Matched pair: E1–E5 and model-selected starting requests are exactly equal under the declared functional projection.",
              "Code/deployment evidence differs; raw observations are retained. This does not establish external generalization,",
              "statistical significance, isolated model-size effects, safe remediation or developer-time savings."]
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "README.md").write_text("\n".join(table) + "\n")
    (args.output / "analysis.json").write_text(json.dumps(reports, indent=2) + "\n")
    (args.output / "analysis_source.py").write_bytes(Path(__file__).read_bytes())
    source_hashes[str(args.collection / "input-freeze.json")] = hashlib.sha256(
        (args.collection / "input-freeze.json").read_bytes()).hexdigest()
    (args.output / "provenance.json").write_text(json.dumps({"input_hashes": source_hashes,
        "output_hashes": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in args.output.iterdir() if p.is_file()}}, indent=2) + "\n")
    print("\n".join(table))


if __name__ == "__main__":
    main()
