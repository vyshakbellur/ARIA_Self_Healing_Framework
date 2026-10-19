"""Separate later-delivery diagnostic; never overwrites original trace coverage."""
import json
from pathlib import Path
from aria.investigation.trace_capture import trace_services


def main():
    root = Path(__file__).resolve().parents[1]
    capture = root / "experiments/runs/cycle2-iteration14-price-journey-v1"
    phases = json.loads((capture / "phases.json").read_text())
    snapshots = {p["phase"]: trace_services((capture / f'{p["phase"]}-traces.jsonl').read_bytes()) for p in phases}
    matrix = {p["phase"]: {name: sum({"frontend", "product-catalog"} <= spans.get(r["trace_id"], set())
              for r in p["requests"]) for name, spans in snapshots.items()} for p in phases}
    result = {"complete_request_counts": matrix, "requests_per_phase": 6,
              "later_data_is_not_retroactive_availability": True}
    with (root / "docs/experiments/cycle2-iteration15-trace-diagnostic.json").open("x") as stream:
        json.dump(result, stream, indent=2)
    print(json.dumps(result, indent=2))


if __name__ == "__main__": main()
