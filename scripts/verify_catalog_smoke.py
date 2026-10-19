"""Snapshot and join known local request IDs to collected OTLP without inferring topology."""
import hashlib
import json

from scripts.prepare_container_benchmark import LAB


def main():
    output = LAB / "catalog-fault-smoke-v1"
    phases = {phase: json.loads((output / f"{phase}.json").read_text())
              for phase in ("baseline", "fault", "recovery")}
    signals, trace_services = {}, {}
    for signal in ("traces", "metrics", "logs"):
        raw = (LAB / "telemetry" / f"{signal}.jsonl").read_bytes()
        complete = raw[:raw.rfind(b"\n") + 1]
        rows = [json.loads(line) for line in complete.splitlines() if line]
        with (output / f"{signal}.jsonl").open("xb") as stream:
            stream.write(complete)
        signals[signal] = {"records": len(rows), "bytes": len(complete),
                           "sha256": hashlib.sha256(complete).hexdigest(),
                           "incomplete_tail_bytes": len(raw) - len(complete)}
        if signal == "traces":
            for row in rows:
                for resource in row.get("resourceSpans", []):
                    service = next((a["value"]["stringValue"] for a in resource.get("resource", {}).get("attributes", [])
                                    if a["key"] == "service.name"), "unknown")
                    for scope in resource.get("scopeSpans", []):
                        for span in scope.get("spans", []):
                            trace_services.setdefault(span["traceId"], set()).add(service)
    summaries = {}
    missing = []
    for phase, data in phases.items():
        summaries[phase] = {cohort: [r["status"] for r in data["records"] if r["cohort"] == cohort]
                            for cohort in ("target", "control")}
        summaries[phase]["request_flows"] = []
        for record in data["records"]:
            services = trace_services.get(record["trace_id"], set())
            summaries[phase]["request_flows"].append({"trace_id": record["trace_id"],
                                                       "services_observed": sorted(services)})
            if not {"frontend", "product-catalog"} <= services:
                missing.append(record["trace_id"])
    restored = phases["baseline"]["flag_file_sha256"] == phases["recovery"]["flag_file_sha256"]
    result = {"phases": summaries, "signals": signals, "flag_file_restored_exactly": restored,
              "missing_required_request_traces": missing,
              "strict_all_recovery_requests_successful": all(r["status"] == 200 for r in phases["recovery"]["records"]),
              "last_recovery_target_status": summaries["recovery"]["target"][-1],
              "interpretation": "Feature-flag instrumentation smoke, not model diagnosis. Keep all transition failures."}
    with (output / "verified-report.json").open("x") as stream:
        json.dump(result, stream, indent=2)
    print(json.dumps({k: v for k, v in result.items() if k != "phases"}, indent=2))
    if missing or not restored:
        raise ValueError("incomplete request trace coverage or flag restoration")


if __name__ == "__main__":
    main()
