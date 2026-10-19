"""Capture authored source mutation and test identity; does not claim a build."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess


def main():
    root = Path(__file__).resolve().parents[1]
    repo = root / "repos/otel-price-cycle2"
    out = root / "experiments/runs/cycle2-iteration11-price-source-v1"
    out.mkdir(parents=True, exist_ok=False)
    revision = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    if revision != "b74a7bc7bbe66099c61951f42b24dab8b6f02d18":
        raise ValueError("unexpected source revision")
    relative = "src/product-catalog/main.go"
    baseline = subprocess.check_output(["git", "-C", str(repo), "show", f"HEAD:{relative}"])
    mutated = (repo / relative).read_bytes()
    marker = b"\tif units >= 100 {\n\t\tunits *= 100\n\t}\n"
    if mutated.count(marker) != 1 or mutated.replace(marker, b"", 1) != baseline:
        raise ValueError("mutation is not the exact declared change")
    files = {"baseline-main.go": baseline, "mutated-main.go": mutated,
        "price_contract_test.go": (repo / "src/product-catalog/price_contract_test.go").read_bytes(),
        "mutation.diff": subprocess.check_output(["git", "-C", str(repo), "diff", "--", relative]),
        "go.mod": (repo / "src/product-catalog/go.mod").read_bytes(),
        "go.sum": (repo / "src/product-catalog/go.sum").read_bytes()}
    for name, content in files.items():
        (out / name).write_bytes(content)
    manifest = {"revision": revision, "hashes": {name: sha256(data).hexdigest() for name, data in files.items()},
        "source_change_verified": True, "go_tests_executed": False,
        "image_built": False, "runtime_verified": False,
        "next_gate": "baseline pass / mutant fail / recovery pass, then recorded image build and runtime identity"}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(manifest))


if __name__ == "__main__":
    main()
