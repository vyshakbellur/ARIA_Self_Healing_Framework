"""Readiness and telemetry smoke check of ARIA's isolated local demo deployment."""
import argparse
import hashlib
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

from scripts.prepare_container_benchmark import LAB


def request(path):
    with urlopen(path, timeout=20) as response:
        body = response.read()
        return {"url": path, "status": response.status, "bytes": len(body),
                "body_sha256": hashlib.sha256(body).hexdigest()}, body


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    requests = []
    for url in ("http://127.0.0.1:18080/", "http://127.0.0.1:18080/api/products",
                "http://127.0.0.1:19090/-/ready", "http://127.0.0.1:16686/jaeger/ui/api/services"):
        record, body = request(url)
        requests.append(record)
        if url.endswith("/api/products"):
            products = json.loads(body)
            product_id = products[0]["id"]
            record, _ = request(f"http://127.0.0.1:18080/api/products/{product_id}")
            requests.append(record)
    env = {**os.environ, "DOCKER_CONTEXT": "colima-aria-benchmark"}
    raw = subprocess.check_output(["docker-compose", "-f", str(LAB / "compose.locked.json"),
                                   "-p", "aria-otel", "ps", "--all", "--format", "json"], env=env, text=True)
    states = [json.loads(line) for line in raw.splitlines() if line.strip()]
    expected = set(json.loads((LAB / "compose.locked.json").read_text())["services"])
    if {r["Service"] for r in states} != expected or any(r["State"] != "running" for r in states):
        (args.output / "failure.json").write_text(json.dumps({"status": "failed",
            "http_checks": requests, "container_states": states}, indent=2))
        raise ValueError("not all expected containers are running")
    signals = {}
    for signal, field in (("traces", "resourceSpans"), ("metrics", "resourceMetrics"), ("logs", "resourceLogs")):
        data = (LAB / "telemetry" / f"{signal}.jsonl").read_bytes()
        # Snapshot only complete newline-terminated records during live collection.
        complete = data[:data.rfind(b"\n") + 1]
        rows = [json.loads(line) for line in complete.splitlines() if line]
        resources = [r for row in rows for r in row.get(field, [])]
        services = set()
        for resource in resources:
            for attr in resource.get("resource", {}).get("attributes", []):
                if attr["key"] == "service.name":
                    services.add(attr["value"].get("stringValue", ""))
        if not resources:
            raise ValueError(f"no {signal} resource evidence")
        destination = args.output / f"{signal}.jsonl"
        destination.write_bytes(complete)
        signals[signal] = {"records": len(rows), "resources": len(resources),
                           "services": sorted(services), "bytes": len(complete),
                           "incomplete_tail_bytes": len(data) - len(complete),
                           "sha256": hashlib.sha256(complete).hexdigest()}
    result = {"at": datetime.now(timezone.utc).isoformat(), "status": "passed",
              "http_checks": requests, "container_states": {r["Service"]: r["State"] for r in states},
              "signals": signals,
              "limits": "Readiness/collection smoke only; no RCA, fault, or code-provenance evaluation."}
    (args.output / "report.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
