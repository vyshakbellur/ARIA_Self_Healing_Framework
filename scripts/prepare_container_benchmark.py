"""Prepare a reduced pinned OTel Demo deployment without modifying upstream.

Requires installed docker-compose and the pinned release checkout. Generation
does not start containers. No host root, Docker socket, or non-loopback exposure.
"""
import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT / "repos/opentelemetry-demo-2.2.0"
LAB = ROOT / "experiments/local-benchmark/otel-demo-v2"
REVISION = "b74a7bc7bbe66099c61951f42b24dab8b6f02d18"


def validate_compose(config, allowed_roots):
    roots = [Path(p).resolve() for p in allowed_roots]
    for name, service in config["services"].items():
        if service.get("privileged") or service.get("network_mode") == "host":
            raise ValueError(f"unsafe container privilege/network: {name}")
        if ":latest" in service["image"]:
            raise ValueError("unpinned demo image")
        for port in service.get("ports", []):
            if port.get("host_ip") != "127.0.0.1":
                raise ValueError("non-loopback port exposure")
        for volume in service.get("volumes", []):
            if volume["type"] != "bind":
                continue
            source = Path(volume["source"]).resolve(strict=True)
            if not any(source.is_relative_to(root) for root in roots):
                raise ValueError("bind mount outside lab/source scope")
            if not volume.get("read_only") and volume["target"] != "/evidence":
                raise ValueError("unexpected writable bind mount")


def main():
    revision = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True).strip()
    if revision != REVISION:
        raise ValueError("unexpected upstream revision")
    if subprocess.check_output(["git", "-C", str(REPO), "status", "--porcelain"], text=True).strip():
        raise ValueError("upstream checkout is not clean")
    LAB.mkdir(parents=True, exist_ok=False)
    (LAB / "telemetry").mkdir()
    shutil.copytree(REPO / "src/flagd", LAB / "flagd")
    # Release 2.2.0's minimal file is stale: catalog moved from files to PostgreSQL.
    # Use the release's full contract, then explicitly disable optional Kafka flows.
    config = yaml.safe_load((REPO / "docker-compose.yml").read_text())
    removed = ["opensearch", "grafana", "accounting", "fraud-detection", "kafka", "flagd-ui"]
    for name in removed:
        config["services"].pop(name)
    config["networks"]["default"]["name"] = "aria-otel-benchmark"
    for name, service in config["services"].items():
        service.pop("container_name", None)
        service.pop("build", None)
        service["ports"] = []
        service["restart"] = "no"
        if "depends_on" in service:
            service["depends_on"] = {k: v for k, v in service["depends_on"].items() if k not in removed}
    collector = config["services"]["otel-collector"]
    collector["command"] = ["--config=/etc/aria-collector.yaml"]
    collector["volumes"] = [f"{LAB}/collector.yaml:/etc/aria-collector.yaml:ro",
                            f"{LAB}/telemetry:/evidence"]
    collector["depends_on"] = {"jaeger": {"condition": "service_started"},
                               "prometheus": {"condition": "service_started"}}
    config["services"]["flagd"]["volumes"] = [f"{LAB}/flagd:/etc/flagd:ro"]
    config["services"]["checkout"]["environment"] = [
        x for x in config["services"]["checkout"]["environment"] if x.split("=")[0] != "KAFKA_ADDR"
    ] + ["KAFKA_ADDR="]
    config["services"]["jaeger"]["deploy"]["resources"]["limits"]["memory"] = "400M"
    for name, target, published in (("frontend-proxy", 8080, 18080),
                                     ("jaeger", 16686, 16686), ("prometheus", 9090, 19090)):
        config["services"][name]["ports"] = [f"127.0.0.1:{published}:{target}"]
    config["services"]["load-generator"]["environment"] = [
        x for x in config["services"]["load-generator"]["environment"]
        if x.split("=")[0] not in {"LOCUST_AUTOSTART", "LOCUST_USERS"}
    ] + ["LOCUST_AUTOSTART=false", "LOCUST_USERS=1"]
    # A reviewed local collector config: application OTLP only, no host/docker scraping.
    collector_config = {
        "receivers": {"otlp": {"protocols": {"grpc": {"endpoint": "0.0.0.0:4317"},
                                              "http": {"endpoint": "0.0.0.0:4318"}}}},
        "processors": {"batch": {"timeout": "1s"},
                       "memory_limiter": {"check_interval": "1s", "limit_mib": 160, "spike_limit_mib": 40}},
        "exporters": {
            "otlp/jaeger": {"endpoint": "jaeger:4317", "tls": {"insecure": True}},
            "otlphttp/prometheus": {"endpoint": "http://prometheus:9090/api/v1/otlp"},
            **{f"file/{signal}": {"path": f"/evidence/{signal}.jsonl", "format": "json",
                                   "rotation": {"max_megabytes": 20, "max_backups": 3}}
               for signal in ("traces", "metrics", "logs")}},
        "service": {"pipelines": {
            "traces": {"receivers": ["otlp"], "processors": ["memory_limiter", "batch"],
                       "exporters": ["otlp/jaeger", "file/traces"]},
            "metrics": {"receivers": ["otlp"], "processors": ["memory_limiter", "batch"],
                        "exporters": ["otlphttp/prometheus", "file/metrics"]},
            "logs": {"receivers": ["otlp"], "processors": ["memory_limiter", "batch"],
                     "exporters": ["file/logs"]}}}}
    (LAB / "collector.yaml").write_text(yaml.safe_dump(collector_config, sort_keys=False))
    (LAB / "compose.selected.yaml").write_text(yaml.safe_dump(config, sort_keys=False))
    env = {**os.environ, "DEMO_VERSION": "2.2.0", "_JAVA_OPTIONS": "-XX:UseSVE=0"}
    resolved = subprocess.check_output([
        "docker-compose", "--project-directory", str(REPO), "--env-file", str(REPO / ".env"),
        "-f", str(LAB / "compose.selected.yaml"), "-p", "aria-otel", "config", "--format", "json"
    ], text=True, env=env)
    final = json.loads(resolved)
    for service in final["services"].values():
        for volume in service.get("volumes", []):
            if volume["type"] == "bind" and volume["target"] != "/evidence":
                volume["read_only"] = True
    validate_compose(final, [REPO, LAB])
    (LAB / "compose.json").write_text(json.dumps(final, indent=2) + "\n")
    manifest = {"upstream": "https://github.com/open-telemetry/opentelemetry-demo",
                "revision": revision, "release": "2.2.0", "runtime_context": "colima-aria-benchmark",
                "removed_services": removed, "services": sorted(final["services"]),
                "adaptations": ["Supplied Compose dependency declarations are NOT request call graphs.",
                                "No host root or Docker socket mounts; application OTLP only.",
                                "File-exported OTLP replaces OpenSearch; Grafana omitted.",
                                "Full Compose contract used; stale minimal file discarded after v1 startup failure.",
                                "Optional Kafka/accounting/fraud paths omitted; checkout Kafka address disabled.",
                                "Jaeger memory limit reduced to 400M; UI flag editor omitted.",
                                "Loopback ports only; auto load generation and restarts disabled.",
                                "Release tags require post-pull image-digest recording."],
                "hashes": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in (LAB / "compose.json", LAB / "collector.yaml")}}
    (LAB / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
