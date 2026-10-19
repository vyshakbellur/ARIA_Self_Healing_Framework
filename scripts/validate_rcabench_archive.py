"""Recheck raw archive file contracts without trusting cached .invalid markers.

This is a file/schema audit, not an evaluation-eligibility policy. Parquet
footers and all data pages are decoded; no fault labels enter model prompts.
"""
import hashlib
import io
import json
import tarfile
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path

import pyarrow.parquet as pq


def check_file(name, data):
    result = {"sha256": hashlib.sha256(data).hexdigest(), "bytes":len(data)}
    try:
        if name.endswith(".parquet"):
            parquet = pq.ParquetFile(io.BytesIO(data))
            result.update(rows=parquet.metadata.num_rows, columns=parquet.schema_arrow.names)
            decoded = sum(batch.num_rows for batch in parquet.iter_batches(batch_size=65536))
            if decoded != result["rows"]:
                raise ValueError("decoded row count disagrees with footer")
            result["status"] = "nonempty" if decoded else "empty_parquet"
        elif name.endswith(".json"):
            value = json.loads(data)
            result["top_level_type"] = type(value).__name__
            result["keys"] = sorted(value) if isinstance(value,dict) else []
            if name == "injection.json":
                truth = value.get("ground_truth") if isinstance(value,dict) else None
                result["has_ground_truth_service"] = isinstance(truth,dict) and bool(truth.get("service"))
            result["status"] = "valid_json"
        else:
            result["status"] = "marker"
    except Exception as error:
        result["status"] = "unreadable"
        result["error"] = f"{type(error).__name__}: {error}"
    return result


def main():
    root = Path(__file__).resolve().parents[1] / "experiments/external/rcabench-fse"
    status = json.loads((root / "download-status.json").read_text())
    inventory = json.loads((root / "archive-inventory.json").read_text())
    archive_path = root / "rcabench-absolute_anomaly.tar.gz"
    if status["state"] != "verified" or status["md5"] != "96d32ae290e06be7d4e251be02b36cb8":
        raise ValueError("unverified archive")
    if archive_path.stat().st_size != status["bytes"]:
        raise ValueError("archive size changed")
    output = root / "content-validation-v1"
    output.mkdir(exist_ok=False)
    (output / "validator_source.py").write_text(Path(__file__).read_text())
    cases = defaultdict(dict)
    member_count = 0
    with tarfile.open(archive_path,mode="r|gz") as archive:
        for member in archive:
            if member.isdir():
                continue
            parts = Path(member.name).parts
            if len(parts) != 2 or not member.isfile():
                raise ValueError("unexpected archive layout")
            case_id, filename = parts
            if filename in cases[case_id] or inventory["cases"].get(case_id,{}).get(filename) != member.size:
                raise ValueError("member differs from inventoried artifact")
            cases[case_id][filename] = check_file(filename,archive.extractfile(member).read())
            member_count += 1
            if member_count % 280 == 0:
                progress = {"state":"running", "members_checked":member_count,
                            "updated_at":datetime.now(UTC).isoformat()}
                (output / "status.json").write_text(json.dumps(progress)+"\n")
                print(json.dumps(progress),flush=True)
    if member_count != inventory["member_count"] or set(cases) != set(inventory["cases"]):
        raise ValueError("incomplete archive traversal")
    problems = {case_id:{name:value["status"] for name,value in files.items()
                        if value["status"] in ("empty_parquet","unreadable")}
                for case_id,files in cases.items()}
    problems = {c:v for c,v in problems.items() if v}
    cached = {c for c,files in cases.items() if ".invalid" in files}
    report = {"state":"complete", "archive_sha256":status["sha256"],
              "inventory_sha256":inventory["inventory_sha256"],
              "case_count":len(cases), "members_checked":member_count,
              "file_status_counts":dict(Counter(v["status"] for f in cases.values() for v in f.values())),
              "cached_invalid_count":len(cached), "cases_with_file_problems":len(problems),
              "cached_invalid_with_file_problems":len(cached & set(problems)),
              "cached_invalid_without_file_problems":sorted(cached-set(problems)),
              "problems_without_invalid_marker":sorted(set(problems)-cached),
              "problems":problems, "cases":dict(cases),
              "interpretation":"Empty optional telemetry does not automatically exclude a case. Semantic timestamps, labels and topology need separate validation."}
    report["validation_sha256"] = hashlib.sha256(json.dumps(report,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    (output / "validation.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    summary = {k:v for k,v in report.items() if k not in ("cases","problems")}
    (output / "status.json").write_text(json.dumps(summary,indent=2,sort_keys=True)+"\n")
    print(json.dumps(summary),flush=True)


if __name__ == "__main__":
    main()
