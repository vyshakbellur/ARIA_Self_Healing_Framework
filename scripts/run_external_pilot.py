"""Two-case adapted external pilot; freeze predictions before oracle parsing."""
import argparse
import copy
import hashlib
import json
import time
from pathlib import Path
from urllib.request import Request, urlopen

from aria.investigation.external_evidence import ExternalEvidence
from aria.investigation.deployment_evidence import DeploymentEvidence
from aria.investigation.deadline import DeadlineGate, guarded_fetch
from aria.investigation.change_index import ChangeIndexEvidence
from aria.investigation.external_pilot import SCHEMA, SYSTEM, investigate_external, native_answer
from scripts.check_live_action_interface import inventory, save, sha
from scripts.replicate_rootcausebench_baselines import AUDIT, load_native, native_grade, verify_audit

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "experiments/external/rootcausebench-native-baselines-v1"
MODEL = "gemma3:4b"
OPTIONS = {"temperature": 0, "seed": 29, "num_ctx": 16384, "num_predict": 900, "top_p": 1.0, "top_k": 40}


def expansion_jobs():
    return [{"case": f"case-{i:03d}", "order": "source" if i % 2 else "reversed"} for i in range(3, 7)]


def verify_frozen_policy(artifact, sources):
    verify_audit(artifact)
    for source in sources:
        if sha(source) != sha(artifact / source.name):
            raise ValueError("frozen policy module changed: " + source.name)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--prefetch-deployments", action="store_true")
    p.add_argument("--contract", choices=("v1", "v2", "v3"), default="v1")
    p.add_argument("--order-study", action="store_true")
    p.add_argument("--expansion", action="store_true")
    p.add_argument("--indexed", action="store_true")
    p.add_argument("--reverse-initial-index", action="store_true")
    args = p.parse_args()
    if args.reverse_initial_index and not args.indexed:
        p.error("initial index reversal requires --indexed")
    if args.indexed and (not args.expansion or args.prefetch_deployments or args.contract != "v3"):
        p.error("indexed acquisition requires expansion/v3 without full-diff prefetch")
    if args.expansion and (args.order_study or not (args.prefetch_deployments or args.indexed) or args.contract != "v3"):
        p.error("expansion requires joined v3 policy, without paired order study")
    if args.order_study and (not args.prefetch_deployments or args.contract != "v3"):
        p.error("order study requires joined acquisition and v3")
    out = args.output
    out.mkdir(parents=True, exist_ok=False)
    save(out / "status.json", {"status": "running", "calls": 0})
    verify_audit(DATA)
    before = inventory()
    digest = next(r["digest"] for r in before["models"] if r["name"] == MODEL)
    save(out / "model-before.json", before)
    cases = ["case-001", "case-002"]
    jobs = ([{"case": "case-001", "order": "source"}, {"case": "case-001", "order": "reversed"},
             {"case": "case-002", "order": "reversed"}, {"case": "case-002", "order": "source"}]
            if args.order_study else [{"case": c, "order": None} for c in cases])
    if args.expansion:
        jobs = expansion_jobs()
        if args.indexed:
            jobs = [{"case": j["case"], "order": "reversed_initial_index" if args.reverse_initial_index else "native_index"} for j in jobs]
        cases = [j["case"] for j in jobs]
    call_limit = 24 if args.order_study or args.expansion else 12
    session_type = ChangeIndexEvidence if args.indexed else (DeploymentEvidence if args.prefetch_deployments else ExternalEvidence)
    sessions = {c: session_type(DATA, c) for c in cases}
    sources = [Path(__file__), ROOT / "aria/investigation/external_pilot.py", ROOT / "aria/investigation/external_evidence.py"]
    if args.prefetch_deployments:
        sources.append(ROOT / "aria/investigation/deployment_evidence.py")
        baseline = json.loads((ROOT / "experiments/runs/rootcausebench-adapted-pilot-v1/spec.json").read_text())
        if (not args.expansion and baseline["cases"] != cases) or any(baseline[k] != v for k, v in (("digest", digest), ("options", OPTIONS), ("schema", SCHEMA), ("system", SYSTEM))):
            raise ValueError("matched acquisition comparison settings differ")
    if args.expansion:
        frozen = ROOT / "experiments/runs/rootcausebench-candidate-order-v1"
        if not args.indexed:
            verify_frozen_policy(frozen, sources[1:])
        else:
            source = ROOT / "aria/investigation/change_index.py"
            verify_frozen_policy(ROOT / "experiments/external/cross-service-index-audit-v2", [source])
            sources.append(source)
        frozen_spec = json.loads((frozen / "spec.json").read_text())
        if any(frozen_spec[k] != v for k, v in (("digest", digest), ("options", OPTIONS), ("schema", SCHEMA), ("system", SYSTEM), ("contract", args.contract))):
            raise ValueError("frozen model or prompt settings changed")
    sources.append(ROOT / "aria/investigation/deadline.py")
    for source in sources:
        (out / source.name).write_bytes(source.read_bytes())
    save(out / "spec.json", {"cases": cases, "jobs": jobs, "model": MODEL, "digest": digest, "options": OPTIONS,
         "schema": SCHEMA, "contract": args.contract, "system": SYSTEM, "indexed": args.indexed, "reverse_initial_index": args.reverse_initial_index, "prefetch_deployments": args.prefetch_deployments, "max_calls_per_case": 6, "max_calls": call_limit,
         "max_message_bytes": 12000, "timeout_seconds": 60, "deadline_seconds": 720,
         "deadline_policy": "dual wall/monotonic start and completion checks; late raw retained, batch halted",
         "input_manifest_sha256": sha(DATA / "input-freeze.json"),
         "source_hashes": {x.name: sha(x) for x in sources}, "purpose": "adapted external development pilot, not Harbor replication"})
    calls, predictions = [], []
    halted = False
    gate = DeadlineGate(batch_seconds=720, call_seconds=60)
    for job in jobs:
        case = job["case"]
        session = sessions[case] if args.indexed else (DeploymentEvidence(DATA, case, candidate_order=job["order"]) if args.order_study or args.expansion else sessions[case])
        def complete(messages, schema):
            nonlocal halted
            if halted or len(calls) >= call_limit:
                raise RuntimeError("batch start-call gate closed")
            try:
                stamp = gate.begin()
            except Exception:
                halted = True
                raise
            body = copy.deepcopy({"model": MODEL, "messages": messages, "format": schema,
                                  "stream": False, "options": OPTIONS, "keep_alive": 0})
            wire = json.dumps(body, sort_keys=True).encode()
            record = {**job, "request": body, "request_sha256": hashlib.sha256(wire).hexdigest(), "started": stamp["wall"], "clock_stamp": stamp}
            calls.append(record)
            save(out / "calls.json", calls)
            try:
                def fetch(timeout):
                    request = Request("http://localhost:11434/api/chat", data=wire, headers={"Content-Type": "application/json"})
                    with urlopen(request, timeout=timeout) as response:
                        return json.loads(response.read())
                raw = guarded_fetch(gate, stamp, fetch, record)
            except Exception as error:
                halted = True
                record["error"] = f"{type(error).__name__}: {error}"
                raise
            finally:
                record["finished"] = time.time()
                save(out / "calls.json", calls)
            if raw.get("model") != MODEL or not raw.get("done") or raw.get("done_reason") != "stop":
                raise ValueError("model mismatch or incomplete generation")
            if type(raw.get("prompt_eval_count")) is not int or raw["prompt_eval_count"] + OPTIONS["num_predict"] > OPTIONS["num_ctx"]:
                raise ValueError("reported context budget violation")
            return json.loads(raw["message"]["content"])
        result = ({"status": "not_run_batch_halted", "diagnosis": None} if halted else
                  investigate_external(session, complete, prefetch_deployments=args.prefetch_deployments, contract=args.contract, indexed=args.indexed, reverse_initial_index=args.reverse_initial_index))
        predictions.append({**job, **result})
        save(out / "predictions.json", predictions)
        print(case, result["status"], "calls", len(calls), flush=True)
    freeze = sha(out / "predictions.json")
    save(out / "prediction-freeze.json", {"sha256": freeze, "oracle_contents_opened": False})
    # Actual case oracle content is parsed only below this barrier.
    grader, source = load_native(AUDIT, "datasets/rootcausebench/ai-agent-registration-missing/tests/test_outputs.py")
    (out / "native_grader.py").write_bytes(source.read_bytes())
    (out / "LICENSE.upstream").write_bytes((DATA / "LICENSE.upstream").read_bytes())
    manifest = json.loads((DATA / "input-freeze.json").read_text())
    hashes = {r["path"]: r["sha256"] for r in manifest["files"]}
    scores = []
    for row in predictions:
        relative = f"evaluator/{row['case']}/ground_truth.json"
        if sha(DATA / relative) != hashes[relative]:
            raise ValueError("oracle changed")
        truth = json.loads((DATA / relative).read_text())
        answer = row.get("diagnosis")
        grade = native_grade(grader, native_answer(answer), truth) if answer else None
        scores.append({"case": row["case"], "order": row["order"], "status": row["status"], "native": grade,
                       "native_binary_pass": bool(grade and grade["binary_pass"]),
                       "service_correct": bool(answer and answer["first_failing_service"] == truth["first_failing_service"]),
                       "cause_origin_correct": None, "origin_note": "native first-failing service is not an origin label",
                       "no_code_truth": truth["root_cause_commit"] == "none",
                       "evidence_support": "requires_manual_review", "remedy_safety": "not_evaluated"})
    save(out / "scores.json", scores)
    assert sha(out / "predictions.json") == freeze
    after = inventory()
    save(out / "model-after.json", after)
    unchanged = next(r["digest"] for r in after["models"] if r["name"] == MODEL) == digest
    summary = {"cases": len(cases), "jobs": len(jobs), "calls": len(calls), "completed_diagnoses": sum(r["diagnosis"] is not None for r in predictions),
               "native_binary_passes": sum(r["native_binary_pass"] for r in scores),
               "first_failing_service_correct": sum(r["service_correct"] for r in scores)}
    save(out / "summary.json", summary)
    save(out / "status.json", {"status": "completed" if unchanged and not halted else "incomplete",
         "model_digest_unchanged": unchanged, "calls": len(calls),
         "artifact_hashes": {f.name: sha(f) for f in out.iterdir() if f.is_file() and f.name != "status.json"}})
    print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    main()
