"""Assert price outcomes and report trace coverage without filling missing evidence."""
from hashlib import sha256
import json
from pathlib import Path
import argparse


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path(__file__).resolve().parents[1] / "experiments/runs/cycle2-iteration14-price-journey-v1")
    root = parser.parse_args().input
    phases = json.loads((root / "phases.json").read_text())
    spec = json.loads((root / "spec.json").read_text())
    if [p["phase"] for p in phases] != ["baseline", "fault", "recovery"]:
        raise ValueError("missing phase")
    summaries = []
    expected_db = "L9ECAV7KIM|USD|21|950000000\nOLJCESPC7Z|USD|101|960000000\n"
    for phase in phases:
        name = phase["phase"]
        if phase["database"] != expected_db or len(phase["requests"]) != 6:
            raise ValueError("database/sample count mismatch")
        if phase["running_image"] != spec["images"]["mutant" if name == "fault" else "baseline"]:
            raise ValueError("image mismatch")
        coverage = {}
        for line in (root / f"{name}-traces.jsonl").read_text().splitlines():
            for resource in json.loads(line).get("resourceSpans", []):
                service = next((a["value"].get("stringValue") for a in resource.get("resource", {}).get("attributes", []) if a["key"] == "service.name"), "unknown")
                for scope in resource.get("scopeSpans", []):
                    for span in scope.get("spans", []):
                        coverage.setdefault(span["traceId"], set()).add(service)
        missing = []
        for cohort in ("target", "control"):
            requests = [r for r in phase["requests"] if r["cohort"] == cohort]
            if len(requests) != 3:
                raise ValueError("cohort sample count mismatch")
            expected = {"currencyCode": "USD", "units": (10100 if name == "fault" else 101) if cohort == "target" else 21,
                        "nanos": 960000000 if cohort == "target" else 950000000}
            for row in requests:
                if row.get("status") != 200 or json.loads(row["body"])["priceUsd"] != expected:
                    raise ValueError("price assertion failed")
                if not {"frontend", "product-catalog"} <= coverage.get(row["trace_id"], set()):
                    missing.append(row["trace_id"])
        summaries.append({"phase": name, "price_checks_passed": 6, "missing_same_snapshot_trace_ids": missing,
                          "readiness_attempts": len(phase["readiness"])})
    report = {"price_invariants": "passed", "phases": summaries,
        "hashes": {p.name: sha256(p.read_bytes()).hexdigest() for p in root.iterdir() if p.is_file()},
        "limitations": "Three requests per cohort, one authored fault. Trace missingness is not repaired from later phases. No model diagnosis."}
    with (root / "analysis.json").open("x") as stream:
        json.dump(report, stream, indent=2)
    print(json.dumps(summaries, indent=2))


if __name__ == "__main__":
    main()
