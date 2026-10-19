"""Resume the official raw archive and verify its published checksum.

Run only after any earlier download to this same destination has ended.
This script never extracts archives or executes downloaded source.
"""
import hashlib
import json
import os
import subprocess
from datetime import UTC, datetime
from pathlib import Path

URL = "https://zenodo.org/records/17105974/files/rcabench-absolute_anomaly.tar.gz"
MD5 = "96d32ae290e06be7d4e251be02b36cb8"


def main():
    root = Path(__file__).resolve().parents[1] / "experiments/external/rcabench-fse"
    root.mkdir(parents=True, exist_ok=True)
    archive = root / "rcabench-absolute_anomaly.tar.gz"
    lock = root / "acquisition.lock"
    with lock.open("x") as output:
        output.write(str(os.getpid()))
    try:
        def status(state, **extra):
            value = {"state": state, "updated_at": datetime.now(UTC).isoformat(),
                     "url": URL, "expected_md5": MD5,
                     "bytes": archive.stat().st_size if archive.exists() else 0, **extra}
            temporary = root / "download-status.tmp"
            temporary.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
            os.replace(temporary, root / "download-status.json")

        def checksums():
            md5, sha = hashlib.md5(), hashlib.sha256()
            if archive.exists():
                with archive.open("rb") as source:
                    for chunk in iter(lambda: source.read(8 * 1024 * 1024), b""):
                        md5.update(chunk)
                        sha.update(chunk)
            return md5.hexdigest(), sha.hexdigest()

        md5, sha = checksums()
        if md5 == MD5:
            status("verified", md5=md5, sha256=sha)
            return
        status("downloading", pid=os.getpid())
        completed = subprocess.run([
            "curl", "--fail", "--location", "--continue-at", "-", "--max-time", "1800",
            "--silent", "--show-error", "--output", str(archive), URL,
        ], check=False)
        if completed.returncode:
            status("partial_download", returncode=completed.returncode)
            raise SystemExit(completed.returncode)
        md5, sha = checksums()
        if md5 != MD5:
            status("checksum_failed", actual_md5=md5, sha256=sha)
            raise ValueError("download does not match official archive checksum")
        status("verified", md5=md5, sha256=sha)
    finally:
        lock.unlink()


if __name__ == "__main__":
    main()
