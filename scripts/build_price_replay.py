"""Acquire explicit retrospective context into an exclusive new artifact directory."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from aria.investigation.price_snapshot import verify_source
from aria.investigation.replay_context import assemble

ROOT = Path(__file__).resolve().parents[1]
PIN = "b74a7bc7bbe66099c61951f42b24dab8b6f02d18"

def main():
    out = ROOT / "experiments/runs/cycle2-iteration18-source-replay-v1"
    out.mkdir(exist_ok=False)
    resources, acquisitions = [], []
    def add(raw, *, service, path, revision, assurance, origin, kind="source", raw_parent=None):
        acquired = datetime.now(timezone.utc).isoformat()
        identity = f"s{len(resources)+1}"
        (out / f"{identity}.txt").write_bytes(raw)
        resources.append(dict(id=identity, kind=kind, service=service, path=path, revision=revision,
            assurance=assurance, acquired_at=acquired, sha256=sha256(raw).hexdigest(), content=raw.decode()))
        acquisitions.append(dict(id=identity, origin=origin, acquired_at=acquired,
            raw_sha256=sha256(raw if raw_parent is None else raw_parent).hexdigest(),
            projection_sha256=sha256(raw).hexdigest()))
    run = ROOT / "experiments/runs/cycle2-iteration16-price-barrier-v1"
    phase = next(p for p in json.loads((run / "phases.json").read_text()) if p["phase"] == "fault")
    source_path = ROOT / "experiments/runs/cycle2-iteration11-price-source-v1/mutated-main.go"
    source = source_path.read_bytes()
    builds = json.loads((ROOT / "experiments/runs/cycle2-iteration13-price-images-v1/builds.json").read_text())
    binding = verify_source(builds, phase["running_image"], source)
    add(source, service="product-catalog", path="src/product-catalog/main.go", revision=binding["image"],
        assurance=binding["assurance"], origin=str(source_path.relative_to(ROOT)))
    repo = ROOT / "repos/opentelemetry-demo-2.2.0"
    for path in ("src/frontend/services/ProductCatalog.service.ts", "src/frontend/gateways/rpc/ProductCatalog.gateway.ts"):
        raw = subprocess.check_output(["git", "-C", str(repo), "show", f"{PIN}:{path}"], timeout=10)
        add(raw, service="frontend", path=path, revision=PIN,
            assurance="pinned repository source; frontend source-to-image binding not independently verified", origin=f"git:{PIN}:{path}")
    declaration = ROOT / "experiments/local-benchmark/otel-demo-v2/compose.locked.json"
    raw = declaration.read_bytes()
    services = json.loads(raw)["services"]
    projection = {"semantics": "Compose startup dependencies are not proof of runtime call edges",
        "services": {name: {"depends_on": list(services[name].get("depends_on", {})),
            "endpoint_settings": {k: v for k, v in services[name].get("environment", {}).items()
                                  if k in {"PRODUCT_CATALOG_ADDR", "PRODUCT_CATALOG_PORT"}}}
                     for name in ("frontend", "product-catalog")}}
    add(json.dumps(projection, sort_keys=True).encode(), service="multiple", path="compose/service-declarations.json",
        revision="unknown", assurance="current local locked declaration; historical bytes not independently checked",
        origin=str(declaration.relative_to(ROOT)), kind="declared_architecture", raw_parent=raw)
    observation_path = ROOT / "experiments/runs/cycle2-iteration17-observation-packet-v1/packet.json"
    observation = observation_path.read_bytes()
    cutoff = datetime.now(timezone.utc)
    packet = assemble(observation, resources, cutoff=cutoff)
    (out / "packet.json").write_bytes(packet)
    audit = dict(acquisitions=acquisitions, observation_sha256=sha256(observation).hexdigest(),
        packet_sha256=sha256(packet).hexdigest(), packet_bytes=len(packet), cutoff=cutoff.isoformat(),
        inference_calls=0, tokenizer_fit="not yet measured", source_binding=binding)
    (out / "audit.json").write_text(json.dumps(audit, indent=2) + "\n")
    print(json.dumps({k:v for k,v in audit.items() if k != "acquisitions"}, indent=2))

if __name__ == "__main__":
    main()
