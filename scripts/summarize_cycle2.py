"""Read-only input audit and exclusive artifact-derived final summary."""
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER = Path("/Users/vyshakathreya/Documents/Codex/2026-08-25/critique/aria-research-cycle-2.json")

def check_hash(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"hash mismatch: {path}")

def main():
    ledger = json.loads(LEDGER.read_text())
    rows, checks = [], []
    for entry in ledger["iterations"]:
        number = entry["number"]
        count = entry["local_inference_calls"]
        row = dict(iteration=number, calls=count, outcome=entry["outcome"])
        if count:
            run = ROOT / entry["run"]
            calls = json.loads((run / "calls.json").read_text())
            if len(calls) != count:
                raise ValueError(f"ledger call mismatch:{number}")
            freeze = run / "freeze.json"
            if not freeze.exists():
                freeze = run / "prediction-freeze.json"
            value = json.loads(freeze.read_text())
            check_hash(run / "predictions.json", value.get("predictions_sha256", value.get("sha256")))
            checks.append(f"iteration{number}:call count and prediction freeze")
            row["returned_predictions"] = len(json.loads((run / "predictions.json").read_text()))
        rows.append(row)
    for number, name in ((14,"cycle2-iteration14-price-journey-v1"),(16,"cycle2-iteration16-price-barrier-v1")):
        run = ROOT / "experiments/runs" / name
        analysis = json.loads((run / "analysis.json").read_text())
        for filename, digest in analysis["hashes"].items():
            check_hash(run / filename, digest)
        checks.append(f"iteration{number}:all original analysis input hashes")
    for name in ("cycle2-iteration17-observation-packet-v1", "cycle2-iteration18-source-replay-v1"):
        run = ROOT / "experiments/runs" / name
        audit = json.loads((run / "audit.json").read_text())
        check_hash(run / "packet.json", audit["packet_sha256"])
        checks.append(name+":packet hash")
    for number in (19,20,21,22,23):
        entry = next(r for r in ledger["iterations"] if r["number"] == number)
        run = ROOT / entry["run"]
        spec = json.loads((run / "spec.json").read_text())
        check_hash(run / "packet.json", spec["packet_sha256"])
        checks.append(f"iteration{number}:packet/spec hash")
    summary = dict(local_inference_calls=sum(r["calls"] for r in rows), iterations=rows, checks_passed=checks,
        interpretation="Calls include smoke and extraction; predictions include non-diagnoses. Repeated requests/model calls are not independent incidents.",
        final_audit_iteration=25, ledger_completed_at_generation=ledger["iterations_completed"])
    out = ROOT / "experiments/runs/cycle2-iteration25-final-audit-v1"
    out.mkdir(exist_ok=False)
    (out / "summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    lines = ["# Cycle2 artifact-derived iteration table", "", "Calls include runtime smokes and extraction probes, not just diagnosis.", "", "| Iteration | Calls | Outcome |", "|---|---:|---|"]
    lines += [f"| {r['iteration']} | {r['calls']} | {r['outcome'].replace('|','/')} |" for r in rows]
    (out / "iterations.md").write_text("\n".join(lines)+"\n")
    print(json.dumps({"total_calls":summary["local_inference_calls"],"audit_checks":len(checks),"output":str(out)},indent=2))

if __name__ == "__main__":
    main()
