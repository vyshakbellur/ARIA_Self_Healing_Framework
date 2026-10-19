"""Verify frozen interface controls and generate a descriptive table."""
import argparse
import hashlib
import json
from pathlib import Path

from jsonschema import validate


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--run", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--require-clean", action="store_true")
    args = p.parse_args()
    read = lambda name: json.loads((args.run / name).read_text())
    status = read("status.json")
    for name, digest in status["artifact_hashes"].items():
        assert hashlib.sha256((args.run / name).read_bytes()).hexdigest() == digest
    spec, calls, rows = read("spec.json"), read("calls.json"), read("results.json")
    assert len(calls) == status["calls"] <= spec["max_calls"]
    assert len(rows) == len(spec["jobs"]) == 8
    if args.require_clean:
        for call in calls:
            assert hashlib.sha256(json.dumps(call["request"], sort_keys=True).encode()).hexdigest() == call["request_sha256"]
            assert call["request"]["format"] == spec["schema"]
            assert call["request"]["options"] == spec["options"]
    warnings = []
    for row in rows:
        subset = [c for c in calls if all(c[k] == row[k] for k in ("model", "case", "schema_visible"))]
        marker = read("synthetic/visible/" + row["case"] + "/context/commits.json")["retrieval_marker"]
        if subset:
            if args.require_clean:
                assert len(subset[0]["request"]["messages"]) == 2
            if marker in json.dumps(subset[0]["request"]):
                warnings.append({k: row[k] for k in ("model", "case", "schema_visible")})
        if row.get("requested"):
            first = json.loads(subset[0]["raw"]["message"]["content"])
            assert first == {"request": {"tool": "inspect_deployment", "service": "api"}}
        if args.require_clean and len(subset) == 2:
            messages = subset[1]["request"]["messages"]
            assert len(messages) == 4 and messages[:2] == subset[0]["request"]["messages"]
            assert json.loads(messages[2]["content"]) == json.loads(subset[0]["raw"]["message"]["content"])
            evidence = json.loads(messages[3]["content"])["read_only_tool_result"]
            file = args.run / "synthetic/visible" / row["case"] / "context/commits.json"
            assert evidence["text"] == file.read_text() and not evidence["truncated"]
            assert evidence["sha256"] == hashlib.sha256(file.read_bytes()).hexdigest()
            response_hash = hashlib.sha256(json.dumps(evidence, ensure_ascii=True, sort_keys=True).encode()).hexdigest()
            assert response_hash == row["evidence_audit"][0]["response_sha256"]
        if row["passed"]:
            assert len(subset) == 2
            final = json.loads(subset[1]["raw"]["message"]["content"])
            validate(final, spec["schema"])
            assert final["diagnosis"] == {"status": "unknown", "failure_locations": [],
                "suspected_origin": None, "suspected_commit": None, "evidence_ids": ["E6"], "mechanism": marker,
                **{k: "Interface control only" for k in ("counterevidence", "next_check", "mitigation", "verification", "risks")}}
            assert marker in json.loads(subset[1]["request"]["messages"][-1]["content"])["read_only_tool_result"]["text"]
    if args.require_clean:
        assert not warnings
    audit_note = (f"Audit warning: {len(warnings)} first-request records contain later evidence due to mutable message aliasing. Clean rerun required; table is descriptive only."
                  if warnings else "No first-request token contamination detected. " + ("Exact serialized request-body hashes verified." if args.require_clean else "Wire hashes not required."))
    lines = ["# Live action-interface controls", "", "Synthetic instructed capacity, not RCA efficacy or independent statistical repetitions.", "", audit_note, "",
             "| Model | Schema in prompt | Correct first request | Exact final pass |", "|---|---|---:|---:|"]
    for r in read("summary.json"):
        group = [x for x in rows if x["model"] == r["model"] and x["schema_visible"] == r["schema_visible"]]
        assert len(group) == r["jobs"]
        for key in ("first_valid", "requested", "retrieved", "final_valid", "marker_correct", "passed"):
            assert r[key] == sum(bool(x.get(key)) for x in group)
        lines.append(f"| {r['model']} | {r['schema_visible']} | {r['requested']}/2 | {r['passed']}/2 |")
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "README.md").write_text("\n".join(lines) + "\n")
    (args.output / "source.py").write_bytes(Path(__file__).read_bytes())
    (args.output / "audit-warnings.json").write_text(json.dumps(warnings, indent=2) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
