"""Offline comparison of archived image records, not live image attestation."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re


def audit(config, records, revision):
    services = config["services"]
    if set(services) != set(records):
        raise ValueError("service inventory mismatch")
    rows = []
    for name, service in sorted(services.items()):
        image = service["image"]
        if not isinstance(image, str) or not re.fullmatch(r"[^\s@]+@sha256:[0-9a-f]{64}", image):
            raise ValueError("image is not digest locked")
        if records[name]["digest"] != image:
            raise ValueError("archived digest mismatch")
        label = (records[name].get("labels") or {}).get("org.opencontainers.image.revision")
        rows.append({"service": name, "image": image, "archived_identity_matches": True,
            "claimed_revision": label, "claimed_revision_matches": label == revision,
            "source_build_verified": False,
            "reason": "archived digest/labels alone do not verify executed source"})
    return {"services": rows, "count": len(rows), "live_runtime_verified": False,
            "source_build_verified_count": 0}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    lab = root / "experiments/local-benchmark/otel-demo-v2"
    paths = [lab / "compose.locked.json", lab / "images.json", lab / "manifest.json"]
    config, images, manifest = [json.loads(p.read_text()) for p in paths]
    result = audit(config, images, manifest["revision"])
    result["inputs"] = {str(p.relative_to(root)): sha256(p.read_bytes()).hexdigest() for p in paths}
    result["source_revision"] = manifest["revision"]
    with args.output.open("x") as stream:
        json.dump(result, stream, indent=2, sort_keys=True)
    print(json.dumps({"services": result["count"], "verified_source_builds": 0}))


if __name__ == "__main__":
    main()
