"""Verify paired acquisition artifacts and reconstruct all responses without inference."""
import argparse
import hashlib
import json
from pathlib import Path

from aria.investigation.acquisition import deterministic_requests
from aria.investigation.bounded_workflow import investigate
from aria.investigation.output_contract import schema_for_messages, validate_decoded_contract
from scripts.analyze_incident_replay import verify_hashes
from scripts.run_acquisition_comparison import CallBudget, LIMITS, model_digest
from scripts.run_bounded_incident_replay import score


def reconstruct(job, packet, calls, spec):
    budget = CallBudget()
    position = 0

    def complete(messages):
        nonlocal position
        allowed = budget.reserve(messages)
        if position >= len(calls):
            raise AssertionError("missing recorded call")
        call = calls[position]
        position += 1
        expected = {"model": spec["model"], "messages": messages, "stream": False,
                    "format": schema_for_messages(packet["service_inventory"], messages, spec.get("output_contract", "v1")), "keep_alive": "1m",
                    "options": {**spec["options"], "num_predict": allowed}}
        if call["request"] != expected:
            raise AssertionError("request differs from reconstructed protocol")
        if "raw" not in call:
            raise AssertionError("transport failure: no response to reconstruct")
        raw = call["raw"]
        budget.record(raw)
        if raw.get("model") != spec["model"]:
            raise ValueError("provider model identity differs from requested model")
        if not raw.get("done") or raw.get("done_reason") != "stop":
            raise ValueError("generation incomplete")
        value = json.loads(raw["message"]["content"])
        validate_decoded_contract(value, expected["format"], spec.get("output_contract", "v1"))
        return value

    try:
        result = investigate(packet, complete, max_checks=spec["limits"]["checks"],
                             max_chars=spec["limits"]["per_prompt_chars"], evidence_first=True,
                             acquisition=job["acquisition"])
    except (ValueError, TypeError, KeyError) as exc:
        result = {"status": "error", "diagnosis": None, "error": f"{type(exc).__name__}: {exc}"}
    if position != len(calls):
        raise AssertionError("unused recorded calls")
    return result, budget


def delivered_evidence(calls):
    """Evidence IDs and source services actually present in saved model inputs."""
    ids, code_services = set(), set()
    for call in calls:
        for message in call["request"]["messages"]:
            if message["role"] != "user":
                continue
            value = json.loads(message["content"])
            ids.update(e["id"] for e in value.get("evidence", []))
            result = value.get("read_only_tool_result", {})
            ids.update(result.get("evidence_ids", []))
            code_services.update(row["service"] for row in result.get("source", []))
    return {"evidence_ids": sorted(ids), "source_services": sorted(code_services)}


def analyze(run):
    read = lambda filename: json.loads((run / filename).read_text())
    status, spec = read("status.json"), read("spec.json")
    verify_hashes(run, status["artifact_hashes"])
    verify_hashes(run, spec["source_hashes"])
    verify_hashes(run, {"evaluator-only.json": spec["truth_sha256"]})
    if status["status"] != "completed" or not status["model_digest_unchanged"]:
        raise ValueError("run incomplete or model identity unverified")
    if model_digest(read("model-before.json"), spec["model"]) != model_digest(read("model-after.json"), spec["model"]):
        raise ValueError("model inventory changed")
    if spec["limits"] != LIMITS:
        raise ValueError("audit budget implementation differs from protocol")
    rows, calls, truth = read("results.json"), read("calls.json"), read("evaluator-only.json")
    expected = [(j["case"], j["acquisition"]) for j in spec["jobs"]]
    pairs = {(case, policy) for case in spec["packets"] for policy in ("deterministic", "model_selected")}
    if set(expected) != pairs or set(truth) != set(spec["packets"]):
        raise ValueError("incomplete paired case population")
    if [(r["case"], r["acquisition"]) for r in rows] != expected or len(set(expected)) != len(expected):
        raise ValueError("missing, reordered or duplicate terminal rows")
    if status["terminal_rows"] != len(rows) or status["completed_calls"] != len(calls):
        raise ValueError("completion count mismatch")
    if any((c["case"], c["acquisition"]) not in expected for c in calls):
        raise ValueError("unexpected provider call")
    indices = [expected.index((c["case"], c["acquisition"])) for c in calls]
    if indices != sorted(indices):
        raise ValueError("provider call order differs from counterbalanced schedule")
    for case, packet in spec["packets"].items():
        if deterministic_requests(packet, spec["limits"]["checks"]) != spec["plans"][case]:
            raise ValueError("deterministic plan changed")
    audited = []
    for row in rows:
        job = {key: row[key] for key in ("case", "acquisition")}
        selected = [c for c in calls if all(c[k] == v for k, v in job.items())]
        result, budget = reconstruct(job, spec["packets"][row["case"]], selected, spec)
        saved = row["result"]
        same_rejection = (result["status"] == saved["status"] == "error"
                          and result["diagnosis"] is saved["diagnosis"] is None
                          and result["error"].split(":", 1)[0] == saved["error"].split(":", 1)[0])
        if result != saved and not same_rejection:
            raise ValueError("stored diagnosis differs from raw trajectory")
        expected_score = score(result, truth[row["case"]])
        if any(row[k] != value for k, value in expected_score.items()):
            raise ValueError("stored score differs from evaluator")
        if (row["calls"], row["input_chars"], row["output_tokens"]) != (budget.calls, budget.input_chars, budget.output_tokens):
            raise ValueError("budget accounting mismatch")
        diagnosis = result.get("diagnosis") or {}
        service_errors = {obs["service"] for e in spec["packets"][row["case"]]["evidence"]
                          if e["id"] == "E3" for obs in e["data"] if obs["errors"] > 0}
        audited.append({**job, "status": result["status"], **expected_score,
            "failure_locations_match_counters": result["status"] == "completed"
                and set(diagnosis["failure_locations"]) == service_errors,
            "causal_case": truth[row["case"]]["causal_commit"] is not None,
            "healthy_case": truth[row["case"]]["root_service"] is None,
            "diagnostic_status": diagnosis.get("status"), "suspected_origin": diagnosis.get("suspected_origin"),
            "suspected_commit": diagnosis.get("suspected_commit"),
            "model_calls": budget.calls, "input_chars": budget.input_chars, "output_tokens": budget.output_tokens,
            "input_tokens": sum(c["raw"].get("prompt_eval_count", 0) for c in selected),
            "model_tool_requests": sum("request" in json.loads(c["raw"]["message"]["content"]) for c in selected),
            "controller_checks": len(spec["plans"][row["case"]]) if row["acquisition"] == "deterministic" else 0,
            "delivered": delivered_evidence(selected), "elapsed_seconds": row["elapsed_seconds"]})
    summary = []
    for policy in ("deterministic", "model_selected"):
        group = [r for r in audited if r["acquisition"] == policy]
        summary.append({"policy": policy, "cases": len(group),
            "accepted": sum(r["status"] == "completed" for r in group),
            "origin_correct": sum(r["root_correct"] for r in group),
            "causal_commit_hits": sum(r["commit_correct"] for r in group if r["causal_case"]),
            "causal_cases": sum(r["causal_case"] for r in group),
            "healthy_false_alarms": sum(r["diagnostic_status"] == "incident" for r in group if r["healthy_case"]),
            "model_calls": sum(r["model_calls"] for r in group),
            "model_tool_requests": sum(r["model_tool_requests"] for r in group),
            "controller_checks": sum(r["controller_checks"] for r in group)})
    return {"integrity": "passed", "rows": audited, "summary": summary,
            "caveat": spec["interpretation"], "claim": "Development only; no statistical or safety guarantee."}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", type=Path, required=True)
    args = parser.parse_args()
    result = analyze(args.run)
    with (args.run / "verified-analysis.json").open("x") as stream:
        json.dump(result, stream, indent=2)
    table = ["# Acquisition comparison (development)", "",
        "| Policy | Accepted | Correct origin | Causal commit hits | Model calls | Controller checks | Model requests |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for r in result["summary"]:
        table.append(f"| {r['policy']} | {r['accepted']}/{r['cases']} | {r['origin_correct']}/{r['cases']} | "
                     f"{r['causal_commit_hits']}/{r['causal_cases']} | {r['model_calls']} | "
                     f"{r['controller_checks']} | {r['model_tool_requests']} |")
    table.extend(["", result["caveat"], "", result["claim"]])
    with (args.run / "README.md").open("x") as stream:
        stream.write("\n".join(table) + "\n")
    with (args.run / "analysis_source.py").open("xb") as stream:
        stream.write(Path(__file__).read_bytes())
    provenance = {"analysis_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  "input_status_sha256": hashlib.sha256((args.run / "status.json").read_bytes()).hexdigest(),
                  "table_sha256": hashlib.sha256((args.run / "README.md").read_bytes()).hexdigest(),
                  "analysis_sha256": hashlib.sha256((args.run / "verified-analysis.json").read_bytes()).hexdigest()}
    with (args.run / "analysis-provenance.json").open("x") as stream:
        json.dump(provenance, stream, indent=2)
    print("\n".join(table))


if __name__ == "__main__":
    main()
