"""Operator-only lifecycle for one pinned AIOpsLab development incident.

Never expose this module or the upstream fault/checker source to the agent.
Run with PYTHONPATH pointing to the pinned upstream checkout. Each invocation
writes a fresh JSON artifact; no previous result is overwritten.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import time
import urllib.request

UPSTREAM = "576c3f080c7ae2459a972afd4a2f8d5f01828430"
APPLICATIONS = "8038be6b4989c647126f27715acc591c47133c2d"
NAMESPACE = "test-hotel-reservation"
QUERY = "/hotels?inDate=2015-04-09&outDate=2015-04-10&lat=37.7749&lon=-122.4194"


def hotel_ids(body):
    """Require nonempty, identifiable GeoJSON results, not merely HTTP 200."""
    data = json.loads(body)
    if data.get("type") != "FeatureCollection" or not data.get("features"):
        raise ValueError("No hotel features")
    names = [f["id"] for f in data["features"]]
    if any(not isinstance(name, str) or not name for name in names):
        raise ValueError("Missing hotel identity")
    return sorted(names)


def probe(base_url, count=3):
    samples = []
    for _ in range(count):
        start = time.monotonic()
        try:
            with urllib.request.urlopen(base_url + QUERY, timeout=15) as response:
                body = response.read(1_000_001)
                if len(body) > 1_000_000:
                    raise ValueError("Response too large")
                sample = {"ok": response.status == 200, "status": response.status,
                          "hotels": hotel_ids(body)}
        except Exception as exc:
            sample = {"ok": False, "error": str(exc)}
        sample["seconds"] = time.monotonic() - start
        samples.append(sample)
    return samples


def recovery_verdict(healthy, faulted, recovered, native_success):
    """Fail closed on unstable/missing baselines or an unreproduced symptom."""
    baseline = healthy[0].get("hotels") if healthy else None
    valid_baseline = len(healthy) == 3 and bool(baseline) and all(
        x.get("ok") is True and x.get("hotels") == baseline for x in healthy)
    fault_observed = bool(faulted) and any(
        x.get("ok") is not True or x.get("hotels") != baseline for x in faulted)
    functional = valid_baseline and len(recovered) == 3 and all(
        x.get("ok") is True and x.get("hotels") == baseline for x in recovered)
    return {"valid_baseline": valid_baseline, "fault_observed": fault_observed,
            "functional_recovery": bool(functional), "native_success": native_success is True,
            "verified_recovery": bool(functional and fault_observed and native_success is True)}


def assert_isolated(upstream):
    for folder, revision in [(upstream, UPSTREAM), (upstream / "aiopslab-applications", APPLICATIONS)]:
        actual = subprocess.check_output(["git", "-C", str(folder), "rev-parse", "HEAD"], text=True).strip()
        if actual != revision:
            raise RuntimeError("Unexpected upstream revision")
        exclusions = [":(exclude)aiopslab/observer/monitor_config.yaml"] if folder == upstream else []
        if subprocess.check_output(["git", "-C", str(folder), "diff", "HEAD", "--", ".", *exclusions], text=True):
            raise RuntimeError("Tracked upstream sources modified")
    if os.environ.get("AIOPSLAB_CLUSTER") != "aria-aiopslab" or not os.environ.get("KUBECONFIG"):
        raise RuntimeError("Explicit isolated cluster and KUBECONFIG required")
    context = subprocess.check_output(["kubectl", "config", "current-context"], text=True).strip()
    if context != "kind-aria-aiopslab":
        raise RuntimeError("Refusing unexpected cluster context")
    import yaml
    original = yaml.safe_load(subprocess.check_output([
        "git", "-C", str(upstream), "show", "HEAD:aiopslab/observer/monitor_config.yaml"], text=True))
    actual = yaml.safe_load((upstream / "aiopslab/observer/monitor_config.yaml").read_text())
    original["kubernetes_path"] = os.environ["KUBECONFIG"]
    if actual != original:
        raise RuntimeError("Only observer kubeconfig relocation is permitted")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["deploy", "inject", "evaluate", "operator-recover", "probe", "capture"])
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--url", default="http://127.0.0.1:18080")
    args = parser.parse_args()
    assert_isolated(args.upstream)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation precedes mutation, so an existing artifact prevents rerun.
    with args.output.open("x") as output:
        record = {"phase": args.phase, "upstream": UPSTREAM, "applications": APPLICATIONS,
                  "started_unix": time.time(), "completed": False}
        try:
            if args.phase not in {"probe", "capture"}:
                from aiopslab.orchestrator.problems.misconfig_app.misconfig_app_hotel_res import MisconfigAppHotelResMitigation
                task = MisconfigAppHotelResMitigation()
            if args.phase == "deploy":
                task.app.deploy()
            elif args.phase == "inject":
                task.inject_fault()
            elif args.phase == "operator-recover":
                task.recover_fault()
                record["agent_recovery"] = False
            elif args.phase == "evaluate":
                # Infrastructure outcome only: empty trace is not an agent score.
                record["native_result"] = task.eval(None, [], 0.0)
                record["trace_metrics_valid"] = False
            if args.phase in {"probe", "evaluate"}:
                record["functional_samples"] = probe(args.url)
            if args.phase == "capture":
                record["resources"] = {}
                for resource in ["pods", "deployments", "services", "events", "replicasets"]:
                    raw = subprocess.check_output(["kubectl", "-n", NAMESPACE, "get", resource, "-o", "json"], text=True)
                    record["resources"][resource] = json.loads(raw)
                record["logs"] = {}
                for pod in record["resources"]["pods"]["items"]:
                    name = pod["metadata"]["name"]
                    logs = subprocess.run(["kubectl", "-n", NAMESPACE, "logs", name, "--tail=100", "--timestamps=true"],
                                          capture_output=True, text=True, timeout=30)
                    record["logs"][name] = {"returncode": logs.returncode, "stdout": logs.stdout, "stderr": logs.stderr}
            record["completed"] = True
        except Exception as exc:
            record["error"] = f"{type(exc).__name__}: {exc}"
            raise
        finally:
            record["finished_unix"] = time.time()
            json.dump(record, output, indent=2)
            output.write("\n")


if __name__ == "__main__":
    main()
