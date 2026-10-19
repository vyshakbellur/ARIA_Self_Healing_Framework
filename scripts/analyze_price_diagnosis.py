"""Artifact-derived structural scores; semantic assessment recorded separately."""
from hashlib import sha256
import json
from pathlib import Path
import argparse

ROOT = Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=ROOT / "experiments/runs/cycle2-iteration19-price-diagnosis-v1")
    run = parser.parse_args().input
    raw = (run / "predictions.json").read_bytes()
    if sha256(raw).hexdigest() != json.loads((run / "freeze.json").read_text())["predictions_sha256"]:
        raise ValueError("prediction freeze mismatch")
    packet = json.loads((run / "packet.json").read_text())
    ids = {r["evidence_id"] for r in packet["observations"]["evidence"]} | {r["id"] for r in packet["resources"]}
    calls = json.loads((run / "calls.json").read_text())
    diagnoses = [r for r in calls if r["stage"] in {"baseline", "structured"}]
    assert len(diagnoses) == 2
    # Assert matched evidence and settings from the actual transmitted requests.
    wires = [json.loads(r["wire_utf8"]) for r in diagnoses]
    assert wires[0]["messages"][1] == wires[1]["messages"][1]
    assert wires[0]["options"] == wires[1]["options"]
    report = {"matched_wire_evidence_and_options": True, "independent_incidents": 1,
        "rows": [{"arm": r["arm"], "origin_correct": r["answer"]["origin"] == "product-catalog",
            "invalid_reference_ids": sorted(set(r["answer"]["evidence_ids"]) - ids),
            "source_references": sorted(set(r["answer"]["evidence_ids"]) & {"s1", "s2", "s3", "s4"}),
            "elapsed_seconds": next(c["timing"]["wall_seconds"] for c in diagnoses if c["stage"] == r["arm"])}
            for r in json.loads(raw)],
        "limitations": "Selected development incident, fixed order, semantic support assessed separately; no treatment-effect estimate"}
    with (run / "analysis.json").open("x") as stream:
        json.dump(report, stream, indent=2)
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
