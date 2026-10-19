"""Verify immutable pilot artifacts and render stage-separated outcomes."""
import argparse
import hashlib
import json
from pathlib import Path


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--run", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    read = lambda n: json.loads((args.run / n).read_text())
    status = read("status.json")
    for name, digest in status["artifact_hashes"].items():
        assert hashlib.sha256((args.run / name).read_bytes()).hexdigest() == digest
    predictions, scores, calls = read("predictions.json"), read("scores.json"), read("calls.json")
    assert hashlib.sha256((args.run / "predictions.json").read_bytes()).hexdigest() == read("prediction-freeze.json")["sha256"]
    spec = read("spec.json")
    assert len(predictions) == len(scores) == len(spec["cases"]) and len(calls) <= spec["max_calls"]
    assert len({r["case"] for r in predictions}) == len(predictions)
    for call in calls:
        assert hashlib.sha256(json.dumps(call["request"], sort_keys=True).encode()).hexdigest() == call["request_sha256"]
    lines = ["# Adapted external development pilot", "", f"{len(predictions)} predeclared cases; not Harbor replication, not a blind holdout or population efficacy estimate.", "",
             "| Case | Status | Calls | Files queried (may be empty) | Decision | Native binary | Valid-answer service correct | Citation IDs valid |", "|---|---|---:|---|---|---|---|---|"]
    for row, score in zip(predictions, scores):
        assert row["case"] == score["case"]
        selected = [c for c in calls if c["case"] == row["case"]]
        assert len(selected) <= 6
        evidence = row.get("delivered", [])
        if selected:
            assert len(selected[0]["request"]["messages"]) == 2
        for e in evidence:
            assert e["result"]["case"] == row["case"]
        files = sorted({e["result"]["file"] for e in evidence})
        answer = row.get("diagnosis") or {}
        lines.append(f"| {row['case']} | {row['status']} | {len(selected)} | {', '.join(files)} | {answer.get('cause_kind', 'no valid answer')} | {score['native_binary_pass']} | {score['service_correct']} | {row.get('citations_valid', False)} |")
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "README.md").write_text("\n".join(lines) + "\n")
    (args.output / "source.py").write_bytes(Path(__file__).read_bytes())
    print("\n".join(lines))


if __name__ == "__main__":
    main()
