"""Bounded local price journey with restoration; no model inference or DB writes."""
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import time
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import uuid
import argparse
from aria.investigation.trace_capture import wait_for_traces
from aria.investigation.runtime_identity import runtime_identity

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "experiments/local-benchmark/otel-demo-v2"
DOCKER = ["docker", "--context", "colima-aria-benchmark"]
PRODUCTS = {"target": "OLJCESPC7Z", "control": "L9ECAV7KIM"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    parser.add_argument("--trace-barrier", action="store_true")
    parser.add_argument("--capture-runtime-identity", action="store_true")
    args = parser.parse_args()
    with urlopen("http://localhost:11434/api/ps", timeout=5) as response:
        if json.load(response)["models"]:
            raise ValueError("models must be unloaded")
    flag_bytes = (LAB / "flagd/demo.flagd.json").read_bytes()
    flag = json.loads(flag_bytes)["flags"]["productCatalogFailure"]
    if flag.get("targeting") or flag["variants"][flag["defaultVariant"]] is not False:
        raise ValueError("catalog failure flag must be unconditionally off")
    out = args.output or ROOT / "experiments/runs/cycle2-iteration14-price-journey-v1"
    out.mkdir(parents=True, exist_ok=False)
    def save(name, obj):
        (out / name).write_text(json.dumps(obj, indent=2) + "\n")
    (out / "runner.py").write_bytes(Path(__file__).read_bytes())
    builds = json.loads((ROOT / "experiments/runs/cycle2-iteration13-price-images-v1/builds.json").read_text())
    images = {r["variant"]: r["image_inspect"]["Id"] for r in builds if r["exit_code"] == 0}
    for variant, image in images.items():
        save(f"{variant}.json", {"services": {"product-catalog": {"image": image, "pull_policy": "never"}}})
    save("spec.json", {"images": images, "products": PRODUCTS, "samples_per_product": 3,
        "flag_sha256": sha256(flag_bytes).hexdigest(), "currency": "USD",
        "trace_barrier": args.trace_barrier, "trace_deadline_seconds": 30 if args.trace_barrier else None})
    env = {**os.environ, "DOCKER_CONTEXT": "colima-aria-benchmark"}
    events, phases = [], []
    def compose(variant, *args):
        command = ["docker-compose", "-f", str(LAB / "compose.locked.json"), "-f", str(LAB / "compose.resources.yaml"),
                   "-f", str(out / f"{variant}.json"), "-p", "aria-otel", *args]
        result = subprocess.run(command, env=env, capture_output=True, timeout=180)
        events.append({"at": datetime.now(timezone.utc).isoformat(), "command": command,
                       "exit": result.returncode, "stdout": result.stdout.decode(), "stderr": result.stderr.decode()})
        save("commands.json", events)
        result.check_returncode()
    def container(service):
        return subprocess.check_output(DOCKER + ["ps", "-q", "--filter", "label=com.docker.compose.project=aria-otel",
            "--filter", f"label=com.docker.compose.service={service}"], text=True).strip()
    def request(product):
        trace = uuid.uuid4().hex
        req = Request(f"http://127.0.0.1:18080/api/products/{product}?currencyCode=USD",
                      headers={"traceparent": f"00-{trace}-{uuid.uuid4().hex[:16]}-01"})
        row = {"trace_id": trace, "product": product, "at": datetime.now(timezone.utc).isoformat()}
        try:
            try:
                response = urlopen(req, timeout=5)
            except HTTPError as error:
                response = error
            with response:
                row.update(status=response.status, body=response.read().decode())
        except Exception as error:
            row["error"] = str(error)
        return row
    error = None
    try:
        compose("baseline", "up", "-d", "--no-build")
        for phase, variant in (("baseline", "baseline"), ("fault", "mutant"), ("recovery", "baseline")):
            if phase != "baseline":
                compose(variant, "up", "-d", "--no-deps", "--no-build", "product-catalog")
            row = {"phase": phase, "readiness": [], "requests": []}
            phases.append(row)
            for _ in range(30):
                probe = request(PRODUCTS["control"])
                row["readiness"].append(probe)
                save("phases.json", phases)
                if probe.get("status") == 200:
                    break
                time.sleep(2)
            else:
                raise RuntimeError("readiness exhausted")
            info = json.loads(subprocess.check_output(DOCKER + ["inspect", container("product-catalog")]))[0]
            row["running_image"] = info["Image"]
            if args.capture_runtime_identity:
                row['runtime_identity'] = runtime_identity(info)
                row['runtime_identity_observed_at'] = datetime.now(timezone.utc).isoformat()
            if info["Image"] != images[variant]:
                raise ValueError("running image mismatch")
            sql = "SELECT id,price_currency_code,price_units,price_nanos FROM catalog.products WHERE id IN ('OLJCESPC7Z','L9ECAV7KIM') ORDER BY id"
            row["database"] = subprocess.check_output(DOCKER + ["exec", container("postgresql"),
                "psql", "-U", "root", "-d", "otel", "-At", "-c", sql], text=True)
            for _ in range(3):
                for cohort, product in PRODUCTS.items():
                    row["requests"].append({"cohort": cohort, **request(product)})
                    save("phases.json", phases)
            if (LAB / "flagd/demo.flagd.json").read_bytes() != flag_bytes:
                raise ValueError("flag file changed")
            if args.capture_runtime_identity:
                after = runtime_identity(json.loads(subprocess.check_output(
                    DOCKER + ['inspect', container('product-catalog')]))[0])
                row['runtime_identity_after'] = after
                row['runtime_identity_after_observed_at'] = datetime.now(timezone.utc).isoformat()
                save('phases.json', phases)
                if after != row['runtime_identity']:
                    raise ValueError('Runtime changed during request window')
            if args.trace_barrier:
                traces, barrier = wait_for_traces(lambda: (LAB / "telemetry/traces.jsonl").read_bytes(),
                                                  [r["trace_id"] for r in row["requests"]])
                row["trace_barrier"] = barrier
                row["trace_available_at"] = datetime.now(timezone.utc).isoformat()
                (out / f"{phase}-traces.jsonl").write_bytes(traces)
                save("phases.json", phases)
                if not barrier["complete"]:
                    raise RuntimeError("trace coverage deadline exhausted")
            else:
                time.sleep(3)
            for signal in ("traces", "logs", "metrics"):
                if args.trace_barrier and signal == "traces":
                    continue
                data = (LAB / "telemetry" / f"{signal}.jsonl").read_bytes()
                data = data[:data.rfind(b"\n")+1]
                (out / f"{phase}-{signal}.jsonl").write_bytes(data)
    except Exception as failure:
        error = f"{type(failure).__name__}: {failure}"
    finally:
        restored = False
        try:
            compose("baseline", "up", "-d", "--no-deps", "--no-build", "product-catalog")
            info = json.loads(subprocess.check_output(DOCKER + ["inspect", container("product-catalog")]))[0]
            restored = info["Image"] == images["baseline"]
        except Exception as failure:
            events.append({"restoration_error": str(failure)})
            save("commands.json", events)
        save("status.json", {"status": "captured" if error is None else "incomplete",
            "failure": error, "baseline_image_restored": restored, "price_assertions": "pending_analysis"})
    print((out / "status.json").read_text(), flush=True)


if __name__ == "__main__":
    main()
