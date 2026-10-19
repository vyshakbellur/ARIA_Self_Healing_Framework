"""Prepare a bounded workflow evaluation; execute only after interface controls pass."""
import argparse
import hashlib
import json
import time
from pathlib import Path
from urllib.request import Request, urlopen

from aria.investigation.bounded_workflow import investigate
from aria.investigation.output_contract import response_schema
from scripts.diagnose_incident_interface import OLD, OPTIONS, ROOT


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def score(result, truth):
    diagnosis = result.get("diagnosis") or {}
    expected_status = "healthy" if truth["root_service"] is None else "incident"
    completed = result["status"] == "completed"
    return {"root_correct": completed and diagnosis.get("status") == expected_status
            and diagnosis.get("suspected_origin") == truth["root_service"],
            "commit_correct": completed and diagnosis.get("suspected_commit") == truth["causal_commit"]}


def validate_controls(controls, spec, model):
    if spec.get("model", "gemma3:4b") != model:
        raise ValueError("interface controls must use the same model as the workflow")
    explicit = [r for r in controls if r["kind"] == "interface" and r["schema_visible"]]
    if (len(explicit) != 3 or {r["expected_root"] for r in explicit} != {"checkout", "pricing", None}
            or not all(r["status"] == "valid" and r["root_correct"] for r in explicit)):
        raise ValueError("interface controls must pass before workflow evaluation")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--interface-run", type=Path)
    parser.add_argument("--structured", action="store_true",
                        help="Change only decoder format to the typed workflow schema")
    parser.add_argument("--evidence-first", action="store_true",
                        help="Include the packet task and explicit evidence-use instructions")
    parser.add_argument("--model", default="gemma3:4b")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    packets = {case: json.loads((OLD / case / "full_context.packet.json").read_text())
               for case in ("case-01", "case-02", "case-03", "case-04")}
    truths = {case: json.loads((OLD / case / "evaluator-only.json").read_text()) for case in packets}
    # Separate evaluator artifact: never passed to investigate or the provider.
    save(args.output / "evaluator-only.json", truths)
    sources = [Path(__file__), ROOT / "aria/investigation/bounded_workflow.py",
               ROOT / "aria/investigation/output_contract.py",
               ROOT / "scripts/diagnose_incident_interface.py"]
    for source in sources:
        (args.output / source.name).write_bytes(source.read_bytes())
    save(args.output / "spec.json", {"purpose": "development replay, no confirmatory claim",
         "packets": packets, "max_checks": 4, "maximum_calls": 20, "options": OPTIONS,
         "decoder_format": "workflow_schema" if args.structured else "json",
         "evidence_first": args.evidence_first,
         "model": args.model,
         "source_hashes": {s.name: hashlib.sha256(s.read_bytes()).hexdigest() for s in sources},
         "truth_sha256": hashlib.sha256((args.output / "evaluator-only.json").read_bytes()).hexdigest(),
         "input_hashes": {case: hashlib.sha256((OLD / case / "full_context.packet.json").read_bytes()).hexdigest()
                          for case in packets}})
    if not args.interface_run:
        save(args.output / "status.json", {"status": "prepared_only", "completed_calls": 0})
        print("Prepared only; no inference calls. Supply a passing interface run to execute.")
        return
    controls = json.loads((args.interface_run / "results.json").read_text())
    control_spec = json.loads((args.interface_run / "spec.json").read_text())
    validate_controls(controls, control_spec, args.model)
    (args.output / "interface-controls.json").write_bytes((args.interface_run / "results.json").read_bytes())
    with urlopen("http://localhost:11434/api/tags", timeout=5) as response:
        save(args.output / "model-inventory.json", json.loads(response.read()))
    rows, calls = [], []
    for case, packet in packets.items():
        def complete(messages):
            call = {"case": case, "messages": messages, "started": time.time()}
            calls.append(call)
            save(args.output / "calls.json", calls)
            request = Request("http://localhost:11434/api/chat", headers={"Content-Type": "application/json"},
                              data=json.dumps({"model": args.model, "messages": messages,
                                 "format": response_schema(packet["service_inventory"]) if args.structured else "json",
                                 "stream": False, "options": OPTIONS,
                                 "keep_alive": "1m"}).encode())
            with urlopen(request, timeout=180) as response:
                raw = json.loads(response.read())
            call["raw"] = raw
            call["finished"] = time.time()
            save(args.output / "calls.json", calls)
            if not raw.get("done") or raw.get("done_reason") != "stop":
                raise ValueError("generation incomplete")
            return json.loads(raw["message"]["content"])
        started = time.perf_counter()
        try:
            result = investigate(packet, complete, max_checks=4, evidence_first=args.evidence_first)
        except Exception as exc:
            result = {"status": "error", "error": f"{type(exc).__name__}: {exc}", "diagnosis": None}
        truth = truths[case]
        row = {"case": case, "result": result, "elapsed_seconds": time.perf_counter() - started,
               **score(result, truth)}
        rows.append(row)
        save(args.output / "results.json", rows)
        print(f"{case}: {result['status']}, root_correct={row['root_correct']}", flush=True)
    artifacts = ["spec.json", "evaluator-only.json", "interface-controls.json",
                 "model-inventory.json", "calls.json", "results.json"]
    save(args.output / "status.json", {"completed_cases": len(rows), "completed_calls": len(calls),
         "artifact_hashes": {name: hashlib.sha256((args.output / name).read_bytes()).hexdigest()
                             for name in artifacts},
         "status": "completed", "interpretation": "Different prompt/interface/tool budget from v1; not a single-factor efficacy test."})


if __name__ == "__main__":
    main()
