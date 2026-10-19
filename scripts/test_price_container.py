"""Scoped container execution of captured price invariants; retains all artifacts."""
from hashlib import sha256
import argparse
import io
import json
from pathlib import Path
import subprocess
import tarfile

DOCKER = ["docker", "--context", "colima-aria-benchmark"]
NAME = "aria-cycle2-price-test-12"


def run_command(container_name, digest, script):
    if not container_name.startswith("aria-cycle2-price-test-"):
        raise ValueError("unexpected task container name")
    return DOCKER + ["run", "--name", container_name, "--memory", "3g", "--cpus", "2", "-i", digest,
                    "sh", "-c", script.decode()]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--unit-only", action="store_true")
    args = parser.parse_args()
    container_name = NAME + ("-unit" if args.unit_only else "")
    root = Path(__file__).resolve().parents[1]
    out = root / ("experiments/runs/cycle2-iteration12-price-unit-v2" if args.unit_only else "experiments/runs/cycle2-iteration12-price-test-v1")
    out.mkdir(parents=True, exist_ok=False)
    capture = root / "experiments/runs/cycle2-iteration11-price-source-v1"
    manifest = json.loads((capture / "manifest.json").read_text())
    for name, digest in manifest["hashes"].items():
        if sha256((capture / name).read_bytes()).hexdigest() != digest:
            raise ValueError("source capture mismatch")
    def save(name, obj):
        (out / name).write_text(json.dumps(obj, indent=2) + "\n")
    save("status.json", {"status": "preparing"})
    pull = subprocess.run(DOCKER + ["pull", "golang:1.24-bookworm"], capture_output=True, timeout=300)
    (out / "pull.log").write_bytes(pull.stdout + pull.stderr)
    if pull.returncode:
        save("status.json", {"status": "blocked", "reason": "builder pull failed"})
        return
    info = json.loads(subprocess.check_output(DOCKER + ["image", "inspect", "golang:1.24-bookworm"]))[0]
    save("builder.json", info)
    digest = info["RepoDigests"][0]
    files = {name: (capture / name).read_bytes() for name in
             ("baseline-main.go", "mutated-main.go", "price_contract_test.go", "go.mod", "go.sum")}
    proto = root / "repos/otel-price-cycle2/src/product-catalog/genproto/oteldemo"
    for path in sorted(proto.glob("*.go")):
        files["genproto/oteldemo/" + path.name] = path.read_bytes()
    script = b'''set -eu
mkdir /work
cd /work
tar xf -
go version
export GOTOOLCHAIN=local
cp baseline-main.go main.go
mv baseline-main.go baseline.source
mv mutated-main.go mutated.source
go test -json -count=1 -run TestPriceMappingContract ./... > baseline.jsonl 2>&1
cp mutated.source main.go
set +e
go test -json -count=1 -run TestPriceMappingContract ./... > mutant.jsonl 2>&1
mutant_status=$?
set -e
cp baseline.source main.go
go test -json -count=1 -run TestPriceMappingContract ./... > recovery.jsonl 2>&1
printf '%s' "$mutant_status" > mutant.exit
'''
    files["run.sh"] = script
    if args.unit_only:
        script = script.replace(b"go test -json", b"go test -vet=off -json")
        files["run.sh"] = script
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w") as archive:
        for name, data in sorted(files.items()):
            header = tarfile.TarInfo(name)
            header.size = len(data)
            archive.addfile(header, io.BytesIO(data))
    context = stream.getvalue()
    (out / "context.tar").write_bytes(context)
    save("spec.json", {"builder_digest": digest, "container": container_name, "vet_disabled": args.unit_only,
        "context_sha256": sha256(context).hexdigest(), "source_hashes": {n: sha256(d).hexdigest() for n,d in files.items()},
        "timeout_seconds": 600, "memory": "3g", "cpus": 2})
    # Entrypoint script is trusted module-owned code. Source is streamed, no host mounts.
    command = run_command(container_name, digest, script)
    try:
        run = subprocess.run(command, input=context, capture_output=True, timeout=600)
        (out / "run.log").write_bytes(run.stdout + run.stderr)
        exit_code = run.returncode
    except subprocess.TimeoutExpired as error:
        (out / "run.log").write_bytes((error.stdout or b"") + (error.stderr or b""))
        subprocess.run(DOCKER + ["stop", "--time", "5", container_name], check=False, timeout=20)
        exit_code = "timeout"
    for filename in ("baseline.jsonl", "mutant.jsonl", "recovery.jsonl", "mutant.exit"):
        subprocess.run(DOCKER + ["cp", f"{container_name}:/work/{filename}", str(out / filename)], capture_output=True, timeout=20)
    inspected = json.loads(subprocess.check_output(DOCKER + ["inspect", container_name]))[0]
    save("container.json", inspected)
    save("status.json", {"status": "executed" if exit_code == 0 else "incomplete", "exit_code": exit_code,
                         "requires_log_assertion_review": True})
    print((out / "status.json").read_text(), flush=True)


if __name__ == "__main__":
    main()
