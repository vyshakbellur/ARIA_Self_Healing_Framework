"""Bounded development diagnostic: schema visibility controls, then paired replay.

Preserves all existing observations and never starts the benchmark VM.
"""
import argparse
import hashlib
import json
import time
from pathlib import Path
from urllib.request import Request, urlopen

from aria.investigation.incident_packet import make_prompt, response_schema, validate_answer

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / "experiments/runs/incident-replay-development-v1"
OUT = ROOT / "experiments/runs/incident-interface-diagnostic-v1"
MODEL = "gemma3:4b"
OPTIONS = {"temperature": 0, "seed": 29, "num_ctx": 16384, "num_predict": 1200,
           "top_p": 1.0, "top_k": 40}


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def generate(prompt, schema):
    request = Request("http://localhost:11434/api/generate", headers={"Content-Type": "application/json"},
                      data=json.dumps({"model": MODEL, "prompt": prompt,
                                       "format": schema, "stream": False, "options": OPTIONS,
                                       "keep_alive": "1m"}).encode())
    with urlopen(request, timeout=180) as response:
        raw = json.loads(response.read())
    if not raw.get("done") or raw.get("done_reason") != "stop":
        raise ValueError("incomplete response")
    return raw


def main():
    global OUT, MODEL
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=OUT)
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--controls-only", action="store_true")
    args = parser.parse_args()
    OUT, MODEL = args.output, args.model
    OUT.mkdir(exist_ok=False)
    schema = response_schema(["checkout", "pricing"])
    jobs = []
    for root in ("checkout", "pricing", None):
        for visible in (False, True):
            prompt = (
                "This is an interface test with an explicitly given answer, not incident diagnosis. "
                f"The correct root_service is {json.dumps(root)}. suspected_commit must be null. "
                "Return a JSON object with root_service, suspected_commit, mechanism, evidence_ids, "
                "counterevidence, next_check, mitigation, verification, risks. "
                "Use evidence_ids [\"E1\"]. Fill other text fields with 'Interface test only'. "
                "Do not change the given root_service; null means no fault identified."
            )
            if visible:
                prompt += "\nResponse schema:\n" + json.dumps(schema)
            jobs.append({"kind": "interface", "expected_root": root,
                         "schema_visible": visible, "prompt": prompt})
    for case in (() if args.controls_only else ("case-01", "case-02", "case-03", "case-04")):
        packet = json.loads((OLD / case / "full_context.packet.json").read_text())
        jobs.append({"kind": "replay", "case": case, "packet": packet,
                     "prompt": make_prompt(packet) + "\nResponse schema:\n" + json.dumps(schema)})
    for job in jobs:
        job["prompt_sha256"] = hashlib.sha256(job["prompt"].encode()).hexdigest()
    save(OUT / "spec.json", {"purpose": "development diagnostic, not confirmation",
         "maximum_calls": len(jobs), "model": MODEL, "options": OPTIONS, "jobs": jobs,
         "original_run_sha256": hashlib.sha256((OLD / "results.json").read_bytes()).hexdigest(),
         "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
         "replay_gate": "all three explicit-schema interface controls pass"})
    (OUT / "source.py").write_bytes(Path(__file__).read_bytes())
    try:
        with urlopen("http://localhost:11434/api/tags", timeout=5) as response:
            save(OUT / "model-inventory.json", json.loads(response.read()))
    except Exception as exc:
        save(OUT / "status.json", {"completed_calls": 0, "status": "preflight_failed",
             "error": f"{type(exc).__name__}: {exc}", "explicit_interface_pass": False})
        raise
    rows = []
    for index, job in enumerate(jobs):
        if index == 6 and not all(r.get("root_correct", False) for r in rows if r["schema_visible"]):
            print("Explicit-schema controls failed; replay gate closed.", flush=True)
            break
        row = {k: v for k, v in job.items() if k not in ("packet", "prompt")}
        start = time.perf_counter()
        try:
            raw = generate(job["prompt"], schema)
            row["raw"] = raw
            answer = json.loads(raw["response"])
            row["answer"] = answer
            packet = job.get("packet", {"service_inventory": ["checkout", "pricing"],
                                        "evidence": [{"id": "E1", "kind": "interface"}]})
            validate_answer(answer, packet)
            if job["kind"] == "interface":
                expected = job["expected_root"]
            else:
                truth = json.loads((OLD / job["case"] / "evaluator-only.json").read_text())
                expected = truth["root_service"]
                row["commit_correct"] = answer["suspected_commit"] == truth["causal_commit"]
            row.update(status="valid", root_correct=answer["root_service"] == expected)
        except Exception as exc:
            row.update(status="error", error=f"{type(exc).__name__}: {exc}", root_correct=False)
        row["elapsed_seconds"] = time.perf_counter() - start
        rows.append(row)
        save(OUT / "results.json", rows)
        print(f"{index + 1}: {job['kind']} valid={row['status']} correct={row['root_correct']}", flush=True)
    save(OUT / "status.json", {"completed_calls": len(rows),
         "explicit_interface_pass": all(r["root_correct"] for r in rows[:6] if r["schema_visible"]),
         "results_sha256": hashlib.sha256((OUT / "results.json").read_bytes()).hexdigest()})


if __name__ == "__main__":
    main()
