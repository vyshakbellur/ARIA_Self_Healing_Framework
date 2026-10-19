"""Collect raw HTTP evidence and a declared functional projection; no inference."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

from scripts.run_incident_replay import ROOT, prepare_case, save


def project(packet):
    """Remove acquisition noise, retaining statuses, errors, counts and trace joins.

    Performance is intentionally out of scope. This is not raw-telemetry equality.
    IDs are renamed by first occurrence, never inferred from evaluator labels.
    """
    result = copy.deepcopy(packet)
    trace_ids, span_ids = {}, {}

    def identity(value, mapping, prefix):
        if value is None:
            return None
        return mapping.setdefault(value, f"{prefix}-{len(mapping) + 1}")

    for evidence in result["evidence"]:
        key, data = evidence["id"], evidence["data"]
        if key == "E1":
            for field in ("as_of", "captured_at", "revision"):
                data.pop(field, None)
        elif key in ("E2", "E3"):
            for row in data:
                row.pop("mean_duration_ms", None)
        elif key in ("E4", "E5"):
            for row in data:
                row.pop("time", None)
                row.pop("duration_ms", None)
                row["trace_id"] = identity(row["trace_id"], trace_ids, "trace")
                row["span_id"] = identity(row["span_id"], span_ids, "span")
                if "parent_span_id" in row:
                    row["parent_span_id"] = identity(row["parent_span_id"], span_ids, "span")
    result["limitations"].append(
        "Functional projection: durations/timestamps and architecture capture revision omitted; "
        "trace/span identifiers renamed preserving joins. Raw observations retained separately. "
        "Code and deployment evidence are unmodified.")
    return result


def observable(packet):
    return [e for e in packet["evidence"] if e["id"] in ("E1", "E2", "E3", "E4", "E5")]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    out = args.output
    out.mkdir(parents=True, exist_ok=False)
    sources = [Path(__file__), ROOT / "scripts/run_incident_replay.py",
               ROOT / "docs/experiments/matched-controls-protocol-2026-09-24.md",
               *sorted((ROOT / "aria/investigation").glob("*.py")),
               *sorted((ROOT / "tests/fixtures/incident_app").glob("*")),
               *sorted((ROOT / "tests/fixtures/incident_variants").glob("*.py"))]
    for path in sources:
        if path.is_file():
            dest = out / "sources" / path.relative_to(ROOT)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(path.read_bytes())
    save(out / "spec.json", {"purpose": "matched functional development controls, not confirmation",
         "repetitions_per_cohort": 3, "maximum_model_calls": 0,
         "source_hashes": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in sources if p.is_file()}})
    packets = []
    for case, service in (("case-06", "pricing"), ("case-07", "checkout")):
        prepare_case(out, case, f"matched_{service}_regression", service, False, service, repetitions=3)
        directory = out / case
        obs = json.loads((directory / "observations.json").read_text())
        recovery = json.loads((directory / "predesigned-rollback-observations.json").read_text())
        for phase in (obs["before"], recovery):
            if len(phase["requests"]) != 12 or any(r["status"] != 200 or r["body"] != {
                    "total": 1250, "currency": "USD"} for r in phase["requests"]):
                raise ValueError("business baseline/recovery failed")
        if len(obs["during"]["requests"]) != 12 or any(r["status"] != 500 or r["body"] != {
                "error": "KeyError: 'amount'"} for r in obs["during"]["requests"]):
            raise ValueError("matched failure signature absent")
        raw = directory / "full_context.packet.json"
        raw.rename(directory / "raw-full-context.packet.json")
        packet = project(json.loads((directory / "raw-full-context.packet.json").read_text()))
        save(raw, packet)
        packets.append(packet)
    if observable(packets[0]) != observable(packets[1]):
        raise ValueError("functional observable equivalence failed; do not run inference")
    save(out / "input-freeze.json", {"artifacts": {
        str(p.relative_to(out)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(out.glob("case-*/*")) if p.is_file()}})
    save(out / "status.json", {"status": "collected_and_matched", "model_calls": 0,
         "cases": 2, "requests_per_phase_per_case": 12, "equal_evidence": ["E1", "E2", "E3", "E4", "E5"],
         "caveat": "Equality holds only under declared functional projection, not raw observations."})
    print("Two cases collected; E1–E5 exactly equal under declared projection; raw evidence retained.")


if __name__ == "__main__":
    main()
