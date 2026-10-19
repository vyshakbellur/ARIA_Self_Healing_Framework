"""Audit a decoder-only comparison without modifying either saved run."""
import argparse
import hashlib
import json
from pathlib import Path

from scripts.analyze_acquisition_comparison import analyze


def raw_origin_matches(diagnosis, truth):
    """Descriptive pre-validation correctness, never a replacement for strict score."""
    expected = "healthy" if truth["root_service"] is None else "incident"
    return (diagnosis.get("status") == expected
            and diagnosis.get("suspected_origin") == truth["root_service"])


def comparison(baseline, candidate):
    read = lambda p, n: json.loads((p / n).read_text())
    old, new = read(baseline, "spec.json"), read(candidate, "spec.json")
    for key in ("model", "options", "limits", "jobs", "packets", "plans", "original_packet_hashes", "truth_sha256"):
        if old[key] != new[key]:
            raise ValueError(f"non-decoder protocol difference: {key}")
    if old.get("output_contract", "v1") != "v1" or new.get("output_contract") != "v2":
        raise ValueError("expected v1 to v2 comparison")
    inventories = [read(p, "model-before.json") for p in (baseline, candidate)]
    digests = [next(x["digest"] for x in v["models"] if x["name"] == old["model"]) for v in inventories]
    if digests[0] != digests[1]:
        raise ValueError("model changed")
    for job in old["jobs"]:
        first = [next(c["request"] for c in read(p, "calls.json")
                      if c["case"] == job["case"] and c["acquisition"] == job["acquisition"])
                 for p in (baseline, candidate)]
        if {k: v for k, v in first[0].items() if k != "format"} != {
                k: v for k, v in first[1].items() if k != "format"}:
            raise ValueError("initial request changed beyond decoder")
    reports = []
    for path in (baseline, candidate):
        audited = analyze(path)
        truth = read(path, "evaluator-only.json")
        raw = {}
        for call in read(path, "calls.json"):
            value = json.loads(call["raw"]["message"]["content"])
            raw[(call["case"], call["acquisition"])] = value.get("diagnosis", {})
        for row in audited["summary"]:
            policy = row["policy"]
            row["raw_origin_correct"] = sum(raw_origin_matches(raw.get((case, policy), {}), truth[case])
                                            for case in truth)
            row["raw_no_code_commit_blame"] = sum(
                raw.get((case, policy), {}).get("suspected_commit") is not None
                for case in truth if truth[case]["causal_commit"] is None)
            row["no_code_cases"] = sum(t["causal_commit"] is None for t in truth.values())
        reports.append({"run": str(path), "analysis": audited})
    return reports


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    reports = comparison(args.baseline, args.candidate)
    lines = ["# Decoder-only attribution comparison", "",
        "Same initial requests except decoder schema, same packets/model digest/options/budgets. Development only.", "",
        "| Contract | Policy | Accepted | Strict correct origin | Raw correct origin | Causal commit hits | Raw no-code commit blame | Model tool requests |",
        "|---|---|---:|---:|---:|---:|---:|---:|"]
    for version, report in zip(("v1", "v2"), reports):
        for r in report["analysis"]["summary"]:
            lines.append(f"| {version} | {r['policy']} | {r['accepted']}/{r['cases']} | {r['origin_correct']}/{r['cases']} | "
                         f"{r['raw_origin_correct']}/{r['cases']} | "
                         f"{r['causal_commit_hits']}/{r['causal_cases']} | {r['raw_no_code_commit_blame']}/{r['no_code_cases']} | "
                         f"{r['model_tool_requests']} |")
    lines += ["", "Invalid diagnoses remain failures. Raw no-code blame includes rejected final outputs; it is not limited to accepted diagnoses.",
              "Raw origin correctness checks only the final status/origin fields before validation; it never replaces strict end-to-end scoring.",
              "Candidate-reference validity is not causal entailment. No external generalization, statistical or remediation claim."]
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "README.md").write_text("\n".join(lines) + "\n")
    (args.output / "analysis.json").write_text(json.dumps(reports, indent=2) + "\n")
    (args.output / "source.py").write_bytes(Path(__file__).read_bytes())
    provenance = {"inputs": {str(p / n): hashlib.sha256((p / n).read_bytes()).hexdigest()
                  for p in (args.baseline, args.candidate) for n in ("status.json", "spec.json", "calls.json", "results.json")},
                  "outputs": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                              for p in args.output.iterdir() if p.is_file()}}
    (args.output / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
