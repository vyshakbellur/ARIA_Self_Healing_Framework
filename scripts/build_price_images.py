"""Build source-recorded catalog images, without replacing live services."""
from hashlib import sha256
import io
import json
from pathlib import Path
import subprocess
import tarfile
from scripts.price_test_gate import verify

DOCKER = ["docker", "--context", "colima-aria-benchmark"]


def main():
    root = Path(__file__).resolve().parents[1]
    previous = root / "experiments/runs/cycle2-iteration12-price-unit-v2"
    gate = verify(previous)
    spec = json.loads((previous / "spec.json").read_text())
    context = (previous / "context.tar").read_bytes()
    if sha256(context).hexdigest() != spec["context_sha256"]:
        raise ValueError("captured context mismatch")
    files = {}
    with tarfile.open(fileobj=io.BytesIO(context)) as archive:
        for member in archive.getmembers():
            if not member.isfile():
                raise ValueError("nonfile context member")
            data = archive.extractfile(member).read()
            if sha256(data).hexdigest() != spec["source_hashes"][member.name]:
                raise ValueError("source mismatch")
            files[member.name] = data
    runtime = json.loads((root / "experiments/local-benchmark/otel-demo-v2/images.json").read_text())["product-catalog"]["digest"]
    builder = spec["builder_digest"]
    out = root / "experiments/runs/cycle2-iteration13-price-images-v1"
    out.mkdir(parents=True, exist_ok=False)
    (out / "gate.json").write_text(json.dumps(gate, indent=2))
    (out / "builder-script.py").write_bytes(Path(__file__).read_bytes())
    records = []
    for variant, source in (("baseline", "baseline-main.go"), ("mutant", "mutated-main.go")):
        selected = {n: data for n, data in files.items() if n in ("go.mod", "go.sum") or n.startswith("genproto/")}
        selected["main.go"] = files[source]
        selected["Dockerfile"] = (f"FROM {builder} AS builder\nWORKDIR /work\nENV GOTOOLCHAIN=local\n"
            "COPY go.mod go.sum ./\nRUN go mod download\nCOPY genproto/ ./genproto/\nCOPY main.go ./\n"
            "RUN CGO_ENABLED=0 GOOS=linux go build -trimpath -ldflags='-s -w' -o /product-catalog main.go\n"
            f"FROM {runtime}\nCOPY --from=builder /product-catalog /usr/src/app/product-catalog\n").encode()
        stream = io.BytesIO()
        with tarfile.open(fileobj=stream, mode="w") as archive:
            for name, data in sorted(selected.items()):
                info = tarfile.TarInfo(name)
                info.size = len(data)
                archive.addfile(info, io.BytesIO(data))
        wire = stream.getvalue()
        (out / f"{variant}.tar").write_bytes(wire)
        tag = f"aria-local/catalog-cycle2-13:{variant}"
        record = {"variant": variant, "tag": tag, "source_sha256": sha256(files[source]).hexdigest(),
            "context_sha256": sha256(wire).hexdigest(), "builder": builder, "runtime_base": runtime}
        records.append(record)
        (out / "builds.json").write_text(json.dumps(records, indent=2))
        try:
            result = subprocess.run(DOCKER + ["build", "-t", tag, "-"], input=wire,
                                    capture_output=True, timeout=600)
            (out / f"{variant}.log").write_bytes(result.stdout + result.stderr)
            record["exit_code"] = result.returncode
            if result.returncode == 0:
                record["image_inspect"] = json.loads(subprocess.check_output(DOCKER + ["image", "inspect", tag]))[0]
        except subprocess.TimeoutExpired as error:
            (out / f"{variant}.log").write_bytes((error.stdout or b"") + (error.stderr or b""))
            record["exit_code"] = "timeout"
        (out / "builds.json").write_text(json.dumps(records, indent=2))
        if record["exit_code"] != 0:
            break
    status = {"status": "built" if len(records)==2 and all(r["exit_code"]==0 for r in records) else "incomplete",
              "runtime_verified": False, "vet_gate": "unresolved"}
    (out / "status.json").write_text(json.dumps(status, indent=2))
    print(json.dumps(status), flush=True)


if __name__ == "__main__":
    main()
