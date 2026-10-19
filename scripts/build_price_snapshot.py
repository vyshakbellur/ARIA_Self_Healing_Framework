"""Create a new observation-only replay artifact, never overwrite prior packets."""
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
from aria.investigation.price_snapshot import observation_packet, verify_source

ROOT = Path(__file__).resolve().parents[1]

def main():
    run = ROOT / "experiments/runs/cycle2-iteration16-price-barrier-v1"
    phases = json.loads((run / "phases.json").read_text())
    phase = next(p for p in phases if p["phase"] == "fault")
    cutoff = datetime.fromisoformat(phase["trace_available_at"])
    packet = observation_packet(phases, (run / "fault-traces.jsonl").read_bytes(), cutoff=cutoff)
    build_path = ROOT / "experiments/runs/cycle2-iteration13-price-images-v1/builds.json"
    source_path = ROOT / "experiments/runs/cycle2-iteration11-price-source-v1/mutated-main.go"
    binding = verify_source(json.loads(build_path.read_text()), phase["running_image"], source_path.read_bytes())
    out = ROOT / "experiments/runs/cycle2-iteration17-observation-packet-v1"
    out.mkdir(exist_ok=False)
    (out / "packet.json").write_bytes(packet)
    audit = {"packet_sha256": sha256(packet).hexdigest(), "packet_bytes": len(packet),
        "cutoff": cutoff.isoformat(), "source_binding": binding,
        "input_hashes": {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest()
                         for p in (run / "phases.json", run / "fault-traces.jsonl", build_path, source_path)},
        "limitations": ["Retrospective observation projection; not full-context inference input",
            "Source linkage verified separately; historical source/architecture retrieval availability not recorded",
            "Normalized source URIs refer to derived records, not original raw byte spans",
            "Span attributes/events/links omitted; logs/metrics and readiness omitted",
            "Time of phase trace capture is conservative observation availability bound; DB/image observation event times are upper bounds"],
        "excluded": ["recovery", "cohort injection labels", "controller commands", "analysis", "oracle"]}
    (out / "audit.json").write_text(json.dumps(audit, indent=2) + "\n")
    print(json.dumps(audit, indent=2))

if __name__ == "__main__":
    main()
