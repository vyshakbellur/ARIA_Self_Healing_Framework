"""Generate descriptive development tables from audited, saved model trajectories."""
import argparse
import hashlib
import json
from pathlib import Path

from scripts.analyze_bounded_incident_replay import analyze


def summarize(run):
    audit = analyze(run)
    calls = json.loads((run / "calls.json").read_text())
    rows = json.loads((run / "results.json").read_text())
    truths = json.loads((run / "evaluator-only.json").read_text())
    tool_requests = sum("request" in json.loads(c["raw"]["message"]["content"]) for c in calls)
    negatives = [r for r in rows if truths[r["case"]]["causal_commit"] is None]
    completed_negatives = [r for r in negatives if r["result"]["status"] == "completed"]
    return {"run": run.name, "cases": len(rows),
            "completed_diagnoses": sum(r["result"]["status"] == "completed" for r in rows),
            "correct_origins": audit["root_correct"], "model_calls": len(calls),
            "tool_requests": tool_requests,
            "causal_commit_hits": sum(r["commit_correct"] for r in rows
                                      if truths[r["case"]]["causal_commit"] is not None),
            "causal_commit_cases": sum(t["causal_commit"] is not None for t in truths.values()),
            "noncausal_cases": len(negatives),
            "noncausal_completed": len(completed_negatives),
            "false_commit_attributions": sum(r["result"]["diagnosis"]["suspected_commit"] is not None
                                             for r in completed_negatives),
            "input_tokens": sum(r["input_tokens"] for r in audit["rows"]),
            "output_tokens": sum(r["output_tokens"] for r in audit["rows"]),
            "status_sha256": hashlib.sha256((run / "status.json").read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=Path, nargs="+", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = [summarize(run) for run in args.runs]
    args.output.mkdir(parents=True, exist_ok=False)
    report = {"rows": rows, "interpretation": "Same four development cases reused, not independent samples. "
              "No inferential statistics. Null commit controls are not causal-commit detection successes.",
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (args.output / "source.py").write_bytes(Path(__file__).read_bytes())
    with (args.output / "summary.json").open("x") as stream:
        json.dump(report, stream, indent=2)
    table = ["# Bounded investigation development iterations", "",
             "Generated from hash-checked artifacts and reconstructed model trajectories.", "",
             "| Run | Completed | Correct origin | Calls | Tool requests | Causal commit hits |",
             "|---|---:|---:|---:|---:|---:|"]
    for row in rows:
        table.append(f"| {row['run']} | {row['completed_diagnoses']}/{row['cases']} | "
                     f"{row['correct_origins']}/{row['cases']} | {row['model_calls']} | "
                     f"{row['tool_requests']} | {row['causal_commit_hits']}/{row['causal_commit_cases']} |")
    table += ["", report["interpretation"], "",
              "Reference validity does not establish mechanism correctness or mitigation safety."]
    with (args.output / "README.md").open("x") as stream:
        stream.write("\n".join(table) + "\n")
    print("\n".join(table))


if __name__ == "__main__":
    main()
