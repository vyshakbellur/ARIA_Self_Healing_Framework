"""Audit saved trajectories without calling a model; descriptive development results."""
import argparse
import hashlib
import json
from pathlib import Path

from aria.investigation.bounded_workflow import investigate
from scripts.analyze_incident_replay import verify_hashes
from scripts.run_bounded_incident_replay import score


def replay(packet, calls, max_checks, evidence_first=False):
    position = 0

    def complete(messages):
        nonlocal position
        if position >= len(calls):
            raise AssertionError("missing recorded call")
        call = calls[position]
        position += 1
        if messages != call["messages"]:
            raise AssertionError("recorded messages differ from reconstructed evidence")
        raw = call.get("raw")
        if raw is None:
            raise AssertionError("transport failure cannot be independently replayed")
        if not raw.get("done") or raw.get("done_reason") != "stop":
            raise ValueError("generation incomplete")
        return json.loads(raw["message"]["content"])

    try:
        result = investigate(packet, complete, max_checks=max_checks, evidence_first=evidence_first)
    except (ValueError, TypeError, KeyError) as exc:
        result = {"status": "error", "error": f"{type(exc).__name__}: {exc}", "diagnosis": None}
    if position != len(calls):
        raise AssertionError("unused recorded calls")
    return result


def analyze(run):
    read = lambda name: json.loads((run / name).read_text())
    status, spec = read("status.json"), read("spec.json")
    verify_hashes(run, status["artifact_hashes"])
    verify_hashes(run, spec["source_hashes"])
    # Never execute snapshots. Reconstruct with reviewed current code; exact
    # message/result checks detect trajectory incompatibility after code changes.
    module = Path(__file__).resolve().parents[1] / "aria/investigation/bounded_workflow.py"
    replay_source_hash = hashlib.sha256(module.read_bytes()).hexdigest()
    verify_hashes(run, {"evaluator-only.json": spec["truth_sha256"]})
    truths, rows, calls = read("evaluator-only.json"), read("results.json"), read("calls.json")
    cases = set(spec["packets"])
    if len(rows) != len(cases) or {r["case"] for r in rows} != cases or set(truths) != cases:
        raise ValueError("missing or duplicate cases")
    if any(c["case"] not in cases for c in calls):
        raise ValueError("unexpected call case")
    if status["completed_calls"] != len(calls) or status["completed_cases"] != len(rows):
        raise ValueError("completion counts mismatch")
    if len(calls) > spec["maximum_calls"]:
        raise ValueError("call budget exceeded")
    output = []
    for row in rows:
        case = row["case"]
        case_calls = [c for c in calls if c["case"] == case]
        result = replay(spec["packets"][case], case_calls, spec["max_checks"], spec.get("evidence_first", False))
        saved = row["result"]
        # Text-field validation iterates a set; the first invalid field can vary
        # across Python hash seeds. Verify rejection/type, not that field order.
        same_rejection = (result["status"] == saved["status"] == "error"
                          and result["diagnosis"] is saved["diagnosis"] is None
                          and result["error"].split(":", 1)[0] == saved["error"].split(":", 1)[0])
        if result != saved and not same_rejection:
            raise ValueError("result differs from raw trajectory")
        scores = score(result, truths[case])
        if any(row[k] != v for k, v in scores.items()):
            raise ValueError("score mismatch")
        diagnosis = result.get("diagnosis") or {}
        output.append({"case": case, "status": result["status"], **scores,
                       "suspected_origin": diagnosis.get("suspected_origin"),
                       "suspected_commit": diagnosis.get("suspected_commit"),
                       "calls": len(case_calls), "elapsed_seconds": row["elapsed_seconds"],
                       "input_tokens": sum(c["raw"].get("prompt_eval_count", 0) for c in case_calls),
                       "output_tokens": sum(c["raw"].get("eval_count", 0) for c in case_calls)})
    return {"artifact_integrity": "passed", "rows": output,
            "replay_source_sha256": replay_source_hash,
            "replay_source_matches_snapshot": replay_source_hash == spec["source_hashes"][module.name],
            "root_correct": sum(r["root_correct"] for r in output), "cases": len(rows),
            "limitations": "Four authored development cases; no causal efficacy, significance, "
                            "generalization, model-digest stability or mitigation-safety claim."}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", type=Path, required=True)
    args = parser.parse_args()
    result = analyze(args.run)
    with (args.run / "verified-analysis.json").open("x") as stream:
        json.dump(result, stream, indent=2)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
