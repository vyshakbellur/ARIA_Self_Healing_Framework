"""Probe target/control product request flows in the isolated local benchmark."""
import argparse
import hashlib
import json
import time
import uuid
from datetime import datetime, timezone
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from scripts.prepare_container_benchmark import LAB


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=["baseline", "fault", "recovery"], required=True)
    args = parser.parse_args()
    output = LAB / "catalog-fault-smoke-v1"
    output.mkdir(exist_ok=True)
    path = output / f"{args.phase}.json"
    if path.exists():
        raise ValueError("phase output already exists")
    records = []
    for iteration in range(5):
        for cohort, product in (("target", "OLJCESPC7Z"), ("control", "0PUK6V6EV0")):
            trace = uuid.uuid4().hex
            url = f"http://127.0.0.1:18080/api/products/{product}"
            request = Request(url, headers={"traceparent": f"00-{trace}-{uuid.uuid4().hex[:16]}-01"})
            at, start = datetime.now(timezone.utc).isoformat(), time.perf_counter()
            try:
                response = urlopen(request, timeout=5)
            except HTTPError as exc:
                response = exc
            with response:
                body = response.read()
                records.append({"iteration": iteration, "cohort": cohort, "url": url,
                                "trace_id": trace, "at": at, "status": response.status,
                                "duration_ms": (time.perf_counter() - start) * 1000,
                                "body_sha256": hashlib.sha256(body).hexdigest(),
                                "body": body.decode("utf-8", errors="replace")})
        time.sleep(1)
    result = {"phase": args.phase, "records": records,
              "flag_file_sha256": hashlib.sha256((LAB / "flagd/demo.flagd.json").read_bytes()).hexdigest(),
              "interpretation": "Controlled feature-flag fault, NOT a code deployment or model evaluation."}
    with path.open("x") as stream:
        json.dump(result, stream, indent=2)
    print(json.dumps({"phase": args.phase, "statuses": {
        cohort: [r["status"] for r in records if r["cohort"] == cohort]
        for cohort in ("target", "control")}}))


if __name__ == "__main__":
    main()
