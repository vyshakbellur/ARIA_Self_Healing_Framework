"""Generate four development replays; optionally run eight local model calls.

Run: python -m scripts.run_incident_replay --output <new-directory> [--model gemma3:4b]
Creates only a new output directory and local fixture repositories. No production
access, arbitrary repository execution, paid API calls or automated model fixes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import time
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

from aria.investigation.architecture_context import load_architecture_context
from aria.investigation.deployed_changes import DeploymentRecord, collect_deployed_changes
from aria.investigation.incident_packet import (
    build_packet, make_prompt, response_schema, validate_answer,
)
from aria.investigation.replay import exercise

ROOT = Path(__file__).resolve().parents[1]
SCENARIOS = [
    ("case-01", "code_regression", "pricing", False, "pricing"),
    ("case-02", "no_deployment_outage", None, True, "pricing"),
    ("case-03", "unrelated_deployment_outage", "checkout", True, "pricing"),
    ("case-04", "healthy_unrelated_deployment", "checkout", False, None),
]
OPTIONS = {"temperature": 0, "seed": 29, "num_ctx": 16384, "num_predict": 1200,
           "top_p": 1.0, "top_k": 40}


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, default=str) + "\n")


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True,
                          capture_output=True, text=True, timeout=30).stdout.strip()


def prepare_case(output, case_id, scenario, changed_service, outage, root_service, *, repetitions=1):
    directory = output / case_id
    directory.mkdir()
    repo = directory / "repo"
    shutil.copytree(ROOT / "tests/fixtures/incident_app", repo,
                    ignore=shutil.ignore_patterns("__pycache__"))
    git(repo, "init")
    git(repo, "config", "user.name", "ARIA replay")
    git(repo, "config", "user.email", "replay@example.invalid")
    git(repo, "add", ".")
    git(repo, "-c", "core.hooksPath=/dev/null", "commit", "-m", "Application baseline")
    previous = git(repo, "rev-parse", "HEAD")
    previous_at = datetime.now(timezone.utc)
    before = exercise(repo, repetitions=repetitions)
    if scenario == "code_regression":
        shutil.copyfile(ROOT / "tests/fixtures/incident_variants/pricing.py", repo / "pricing.py")
    elif scenario == "checkout_contract_regression":
        shutil.copyfile(ROOT / "tests/fixtures/incident_variants/checkout.py", repo / "checkout.py")
    elif scenario in ("matched_pricing_regression", "matched_checkout_regression"):
        service = "pricing" if scenario == "matched_pricing_regression" else "checkout"
        shutil.copyfile(ROOT / f"tests/fixtures/incident_variants/matched_{service}.py", repo / f"{service}.py")
    elif changed_service:
        # An actual, behavior-preserving checkout code change, not a fabricated commit link.
        with (repo / "checkout.py").open("a") as stream:
            stream.write('\nLOG_COMPONENT = "checkout"\n')
    if changed_service:
        git(repo, "add", ".")
        git(repo, "-c", "core.hooksPath=/dev/null", "commit", "-m", "Update service implementation")
    deployed = git(repo, "rev-parse", "HEAD")
    deployed_at = datetime.now(timezone.utc) if changed_service else previous_at
    record = DeploymentRecord(changed_service or "pricing", "local-replay", previous,
                              deployed, deployed_at, deployed_at, f"replay://{case_id}/deployment")
    during = exercise(repo, unavailable=outage, repetitions=repetitions)
    as_of = datetime.now(timezone.utc)
    architecture = load_architecture_context(repo, deployed, environment="local-replay",
                                            captured_at=deployed_at, as_of=as_of)
    changes = collect_deployed_changes(repo, record, as_of=as_of)
    if not changed_service:
        changes["deployment_event"] = False
        changes["source_ref"] = f"replay://{case_id}/unchanged-release-observation"
    else:
        changes["deployment_event"] = True
    artifacts = {"before": before, "during": during, "architecture": architecture,
                 "changes": changes, "deployment_record": asdict(record)}
    save(directory / "observations.json", artifacts)
    truth = {"scenario": scenario, "root_service": root_service,
             "causal_commit": deployed if scenario in ("code_regression", "checkout_contract_regression", "matched_pricing_regression", "matched_checkout_regression") else None,
             "fixture_only": True}
    save(directory / "evaluator-only.json", truth)
    # Planned intervention, not a model-selected or model-executed fix.
    if scenario in ("code_regression", "checkout_contract_regression", "matched_pricing_regression", "matched_checkout_regression"):
        changed_path = "pricing.py" if scenario in ("code_regression", "matched_pricing_regression") else "checkout.py"
        git(repo, "checkout", previous, "--", changed_path)
        restored = exercise(repo, repetitions=repetitions)
        save(directory / "predesigned-rollback-observations.json", restored)
        git(repo, "checkout", deployed, "--", changed_path)
    jobs = []
    for treatment, include in (("telemetry_inventory", False), ("full_context", True)):
        packet = build_packet(architecture=architecture, changes=changes,
                              before=before, during=during, include_code=include)
        prompt = make_prompt(packet)
        save(directory / f"{treatment}.packet.json", packet)
        (directory / f"{treatment}.prompt.txt").write_text(prompt)
        jobs.append({"case_id": case_id, "treatment": treatment,
                     "packet": packet, "prompt": prompt, "prompt_sha256": sha(prompt),
                     "truth": truth})
    return jobs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--model", choices=["gemma3:4b"])
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    sources = [Path(__file__), *sorted((ROOT / "aria/investigation").glob("*.py")),
               *sorted((ROOT / "tests/fixtures/incident_app").glob("*")),
               ROOT / "tests/fixtures/incident_variants/pricing.py",
               ROOT / "docs/experiments/incident-replay-protocol-v1.md"]
    source_hashes = {}
    for source in sources:
        if not source.is_file():
            continue
        destination = args.output / "sources" / source.relative_to(ROOT)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        source_hashes[str(source.relative_to(ROOT))] = hashlib.sha256(source.read_bytes()).hexdigest()
    save(args.output / "spec.json", {"purpose": "development engineering check, not confirmation",
         "scenarios": SCENARIOS, "model": args.model, "options": OPTIONS,
         "maximum_model_calls": 8 if args.model else 0, "source_hashes": source_hashes})
    started = time.perf_counter()
    jobs = []
    for scenario in SCENARIOS:
        jobs.extend(prepare_case(args.output, *scenario))
        print(f"Captured {scenario[0]} actual HTTP observations", flush=True)
    save(args.output / "input-freeze.json", {
        "prompt_hashes": [{k: job[k] for k in ("case_id", "treatment", "prompt_sha256")}
                          for job in jobs], "collection_seconds": time.perf_counter() - started,
        "artifacts": {str(p.relative_to(args.output)): hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in sorted(args.output.glob("case-*/*")) if p.is_file()}})
    if not args.model:
        print("Collection complete; no model calls requested.", flush=True)
        return
    with urlopen("http://localhost:11434/api/tags", timeout=5) as response:
        tags = json.loads(response.read())
    save(args.output / "model-inventory.json", tags)
    expected = next(m["digest"] for m in tags["models"] if m["name"] == args.model)
    rows = []
    for job in jobs:
        row = {k: job[k] for k in ("case_id", "treatment", "prompt_sha256")}
        start = time.perf_counter()
        try:
            request = Request("http://localhost:11434/api/generate", headers={"Content-Type": "application/json"},
                              data=json.dumps({"model": args.model, "prompt": job["prompt"],
                                  "stream": False, "format": response_schema(job["packet"]["service_inventory"]),
                                  "options": OPTIONS}).encode())
            with urlopen(request, timeout=180) as response:
                raw = json.loads(response.read())
            row["raw_response"] = raw
            if not raw.get("done") or raw.get("done_reason") != "stop":
                raise ValueError("generation did not terminate normally")
            answer = json.loads(raw["response"])
            row["answer"] = answer
            validate_answer(answer, job["packet"])
            row.update(status="valid", root_correct=answer["root_service"] == job["truth"]["root_service"],
                       commit_correct=answer["suspected_commit"] == job["truth"]["causal_commit"],
                       false_commit_blame=job["truth"]["causal_commit"] is None and answer["suspected_commit"] is not None)
        except Exception as exc:
            row.update(status="error", error=f"{type(exc).__name__}: {exc}",
                       root_correct=False, commit_correct=False)
        row["elapsed_seconds"] = time.perf_counter() - start
        row["model_digest"] = expected
        rows.append(row)
        save(args.output / "results.json", rows)
        print(f"{job['case_id']} {job['treatment']}: {row['status']} "
              f"root_correct={row['root_correct']} ({row['elapsed_seconds']:.1f}s)", flush=True)
    with urlopen("http://localhost:11434/api/tags", timeout=5) as response:
        after = json.loads(response.read())
    unchanged = next(m["digest"] for m in after["models"] if m["name"] == args.model) == expected
    save(args.output / "status.json", {"completed_rows": len(rows), "expected_rows": 8,
         "errors": sum(r["status"] == "error" for r in rows), "model_digest_unchanged": unchanged,
         "results_sha256": hashlib.sha256((args.output / "results.json").read_bytes()).hexdigest(),
         "interpretation": "Four authored development scenarios; no generalization or time-saving claim."})


if __name__ == "__main__":
    main()
