"""Collect one new checkout-origin development control; no model calls."""
import argparse
import hashlib
import json
from pathlib import Path

from scripts.run_incident_replay import ROOT, prepare_case, save


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    paths = [Path(__file__), ROOT / "scripts/run_incident_replay.py",
             *sorted((ROOT / "aria/investigation").glob("*.py")),
             *sorted((ROOT / "tests/fixtures/incident_app").glob("*")),
             ROOT / "tests/fixtures/incident_variants/checkout.py"]
    hashes = {}
    for path in paths:
        if path.is_file():
            relative = path.relative_to(ROOT)
            target = args.output / "sources" / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(path.read_bytes())
            hashes[str(relative)] = hashlib.sha256(path.read_bytes()).hexdigest()
    save(args.output / "spec.json", {"purpose": "directional development control, not held-out confirmation",
         "case": "case-05", "scenario": "checkout_contract_regression", "source_hashes": hashes,
         "repetitions_per_cohort": 3, "maximum_model_calls": 0,
         "prespecified_checks": "baseline/recovery HTTP 200 and total 1250; incident checkout 500, pricing 200"})
    prepare_case(args.output, "case-05", "checkout_contract_regression", "checkout", False,
                 "checkout", repetitions=3)
    directory = args.output / "case-05"
    obs = json.loads((directory / "observations.json").read_text())
    recovered = json.loads((directory / "predesigned-rollback-observations.json").read_text())
    for phase in (obs["before"], recovered):
        if len(phase["requests"]) != 12 or any(r["status"] != 200 or r["body"] != {
                "total": 1250, "currency": "USD"} for r in phase["requests"]):
            raise ValueError("baseline/recovery business invariant failed")
    if len(obs["during"]["requests"]) != 12 or any(r["status"] != 500 for r in obs["during"]["requests"]):
        raise ValueError("expected checkout contract failures absent")
    if any(s["status"] != (200 if s["service"] == "pricing" else 500) for s in obs["during"]["traces"]):
        raise ValueError("observed failure path differs from expected control")
    save(args.output / "input-freeze.json", {"artifacts": {
        str(p.relative_to(args.output)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in directory.iterdir() if p.is_file()}})
    save(args.output / "status.json", {"status": "collected_and_checked", "model_calls": 0,
         "baseline_requests": 12, "incident_requests": 12, "recovery_requests": 12,
         "business_recovery": "total=1250 USD in every collected cohort request"})
    print("Collected checkout-origin control: 12 baseline, 12 incident, 12 recovery requests; 0 model calls.")


if __name__ == "__main__":
    main()
