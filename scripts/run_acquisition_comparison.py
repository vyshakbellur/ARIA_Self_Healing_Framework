"""Paired development experiment: deterministic vs model-selected evidence.

No benchmark VM, shell tools, remediation, retries or paid model providers.
"""
import argparse
import hashlib
import json
import time
from pathlib import Path
from urllib.request import Request, urlopen

from aria.investigation.acquisition import deterministic_requests, functional_packet
from aria.investigation.bounded_workflow import investigate
from aria.investigation.output_contract import schema_for_messages, validate_decoded_contract
from scripts.analyze_incident_replay import verify_hashes
from scripts.diagnose_incident_interface import OLD, OPTIONS, ROOT
from scripts.run_bounded_incident_replay import score, validate_controls

CASES = ("case-01", "case-02", "case-03", "case-04")
LIMITS = {"calls": 5, "checks": 4, "per_prompt_chars": 32000,
          "cumulative_input_chars": 80000, "generated_tokens": 6000}


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def jobs(cases=CASES):
    return [{"case": case, "acquisition": policy} for i, case in enumerate(cases)
            for policy in (("deterministic", "model_selected") if i % 2 == 0
                           else ("model_selected", "deterministic"))]


def model_digest(inventory, model):
    found = [row["digest"] for row in inventory["models"] if row["name"] == model]
    if len(found) != 1 or not found[0]:
        raise ValueError("model must resolve to exactly one digest")
    return found[0]


class CallBudget:
    def __init__(self):
        self.calls = self.input_chars = self.output_tokens = 0

    def reserve(self, messages):
        size = sum(len(m["content"]) for m in messages)
        if (self.calls >= LIMITS["calls"] or size > LIMITS["per_prompt_chars"]
                or self.input_chars + size > LIMITS["cumulative_input_chars"]
                or self.output_tokens >= LIMITS["generated_tokens"]):
            raise ValueError("provider budget exhausted")
        self.calls += 1
        self.input_chars += size
        return min(OPTIONS["num_predict"], LIMITS["generated_tokens"] - self.output_tokens)

    def record(self, raw):
        count = raw.get("eval_count")
        if type(count) is not int or count < 0:
            raise ValueError("provider output token count missing or invalid")
        self.output_tokens += count
        if self.output_tokens > LIMITS["generated_tokens"]:
            raise ValueError("provider exceeded output token budget")


def inventory():
    with urlopen("http://localhost:11434/api/tags", timeout=10) as response:
        return json.loads(response.read())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--interface-run", type=Path, required=True)
    parser.add_argument("--model", default="gemma3:12b")
    parser.add_argument("--contract", choices=("v1", "v2"), default="v1")
    parser.add_argument("--case-root", type=Path, default=OLD)
    parser.add_argument("--cases", nargs="+", default=CASES)
    args = parser.parse_args()
    if len(set(args.cases)) != len(args.cases) or any(Path(case).name != case or case in (".", "..") for case in args.cases):
        raise ValueError("case identifiers must be unique single path components")
    out = args.output
    out.mkdir(parents=True, exist_ok=False)
    packets = {case: functional_packet(json.loads((args.case_root / case / "full_context.packet.json").read_text()))
               for case in args.cases}
    truths = {case: json.loads((args.case_root / case / "evaluator-only.json").read_text()) for case in args.cases}
    save(out / "evaluator-only.json", truths)
    sources = [Path(__file__), ROOT / "aria/investigation/acquisition.py",
               ROOT / "aria/investigation/bounded_workflow.py", ROOT / "aria/investigation/output_contract.py",
               ROOT / "scripts/run_bounded_incident_replay.py", ROOT / "scripts/diagnose_incident_interface.py"]
    for source in sources:
        (out / source.name).write_bytes(source.read_bytes())
    spec = {"purpose": "development acquisition comparison, not confirmation", "model": args.model,
            "output_contract": args.contract,
            "options": OPTIONS, "limits": LIMITS, "jobs": jobs(args.cases), "packets": packets,
            "source_hashes": {p.name: sha(p) for p in sources},
            "truth_sha256": sha(out / "evaluator-only.json"),
            "original_packet_hashes": {case: sha(args.case_root / case / "full_context.packet.json") for case in args.cases},
            "plans": {case: deterministic_requests(p, LIMITS["checks"]) for case, p in packets.items()},
            "interpretation": "Matched ceilings, not matched consumed tokens/calls. Input-character "
                              "budget is not a token-equivalent budget. Authored development fixtures, not confirmation."}
    save(out / "spec.json", spec)
    try:
        control_status = json.loads((args.interface_run / "status.json").read_text())
        verify_hashes(args.interface_run, {"results.json": control_status["results_sha256"]})
        controls = json.loads((args.interface_run / "results.json").read_text())
        control_spec = json.loads((args.interface_run / "spec.json").read_text())
        validate_controls(controls, control_spec, args.model)
        prior_inventory = json.loads((args.interface_run / "model-inventory.json").read_text())
        before = inventory()
        if model_digest(before, args.model) != model_digest(prior_inventory, args.model):
            raise ValueError("model digest differs from passing interface controls")
        save(out / "model-before.json", before)
        for filename in ("results.json", "spec.json", "status.json", "model-inventory.json"):
            (out / f"controls-{filename}").write_bytes((args.interface_run / filename).read_bytes())
    except Exception as exc:
        save(out / "status.json", {"status": "preflight_failed", "completed_calls": 0,
             "error": f"{type(exc).__name__}: {exc}"})
        raise
    rows, calls = [], []
    transport_failed = False
    for job in spec["jobs"]:
        case, policy = job["case"], job["acquisition"]
        packet = packets[case]
        budget = CallBudget()

        def complete(messages):
            nonlocal transport_failed
            allowed = budget.reserve(messages)
            request_body = {"model": args.model, "messages": messages,
                            "format": schema_for_messages(packet["service_inventory"], messages, args.contract), "stream": False,
                            "options": {**OPTIONS, "num_predict": allowed}, "keep_alive": "1m"}
            call = {**job, "request": request_body, "started": time.time()}
            calls.append(call)
            save(out / "calls.json", calls)
            try:
                request = Request("http://localhost:11434/api/chat", data=json.dumps(request_body).encode(),
                                  headers={"Content-Type": "application/json"})
                with urlopen(request, timeout=180) as response:
                    raw = json.loads(response.read())
                call["raw"] = raw
            except Exception as exc:
                transport_failed = True
                call["error"] = f"{type(exc).__name__}: {exc}"
                raise
            finally:
                call["finished"] = time.time()
                save(out / "calls.json", calls)
            budget.record(raw)
            if raw.get("model") != args.model:
                raise ValueError("provider model identity differs from requested model")
            if not raw.get("done") or raw.get("done_reason") != "stop":
                raise ValueError("generation incomplete")
            value = json.loads(raw["message"]["content"])
            validate_decoded_contract(value, request_body["format"], args.contract)
            return value

        start = time.perf_counter()
        if transport_failed:
            result = {"status": "not_run_after_transport_failure", "diagnosis": None}
        else:
            try:
                result = investigate(packet, complete, max_checks=LIMITS["checks"],
                                     max_chars=LIMITS["per_prompt_chars"], evidence_first=True,
                                     acquisition=policy)
            except Exception as exc:
                result = {"status": "error", "diagnosis": None, "error": f"{type(exc).__name__}: {exc}"}
        row = {**job, "result": result, **score(result, truths[case]),
               "elapsed_seconds": time.perf_counter() - start,
               "calls": budget.calls, "input_chars": budget.input_chars, "output_tokens": budget.output_tokens}
        rows.append(row)
        save(out / "results.json", rows)
        print(f"{case}/{policy}: {result['status']}, root_correct={row['root_correct']}, calls={budget.calls}", flush=True)
    try:
        after = inventory()
        save(out / "model-after.json", after)
        unchanged = model_digest(before, args.model) == model_digest(after, args.model)
    except Exception:
        unchanged = False
    names = [p.name for p in out.iterdir() if p.is_file() and p.name != "status.json"]
    save(out / "status.json", {"status": "completed" if not transport_failed and unchanged else "incomplete",
         "completed_calls": len(calls), "terminal_rows": len(rows), "model_digest_unchanged": unchanged,
         "artifact_hashes": {name: sha(out / name) for name in names}})


if __name__ == "__main__":
    main()
