"""Inventory verified RCABench archive without extracting or executing files."""
import hashlib
import json
import tarfile
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath


def main():
    root = Path(__file__).resolve().parents[1] / "experiments/external/rcabench-fse"
    status = json.loads((root / "download-status.json").read_text())
    archive_path = root / "rcabench-absolute_anomaly.tar.gz"
    if status["state"] != "verified" or status["md5"] != "96d32ae290e06be7d4e251be02b36cb8":
        raise ValueError("archive checksum has not been verified")
    if archive_path.stat().st_size != status["bytes"]:
        raise ValueError("archive changed since verification")
    cases = defaultdict(dict)
    other = []
    seen = set()
    with tarfile.open(archive_path, mode="r|gz") as archive:
        for member in archive:
            path = PurePosixPath(member.name)
            if path.is_absolute() or ".." in path.parts:
                raise ValueError("unsafe archive member")
            if member.isdir():
                continue
            if not member.isfile() or member.name in seen:
                raise ValueError("nonregular or duplicate archive member")
            seen.add(member.name)
            if len(path.parts) == 2:
                cases[path.parts[0]][path.parts[1]] = member.size
            else:
                other.append({"path": member.name, "bytes": member.size})
    required = {"normal_metrics.parquet", "abnormal_metrics.parquet", "normal_traces.parquet",
                "abnormal_traces.parquet", "injection.json"}
    result = {"archive_sha256": status["sha256"], "archive_bytes": status["bytes"],
              "case_directory_count": len(cases), "member_count":len(seen),
              "uncompressed_bytes":sum(sum(files.values()) for files in cases.values()) + sum(x["bytes"] for x in other),
              "file_presence_counts":dict(sorted(Counter(name for files in cases.values() for name in files).items())),
              "missing_required":{c:sorted(required-set(files)) for c,files in cases.items() if required-set(files)},
              "cases":dict(sorted(cases.items())), "other_members":other,
              "reserved_development_case":"ts5-ts-order-service-stress-svfvxk",
              "interpretation":"Archive inventory only; no selection, SLI eligibility or ground-truth validity is inferred from directory names."}
    result["inventory_sha256"] = hashlib.sha256(json.dumps(result,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    with (root / "archive-inventory.json").open("x") as output:
        output.write(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k not in ("cases","missing_required")}))
    print("cases_missing_required",len(result["missing_required"]))


if __name__ == "__main__":
    main()
