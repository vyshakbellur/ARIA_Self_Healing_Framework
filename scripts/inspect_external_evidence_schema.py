"""Development-only modality preflight, not external inference or eligibility."""
import hashlib
import io
import json
from pathlib import Path
import tarfile

import pyarrow.parquet as pq


def main():
    repo = Path(__file__).resolve().parents[1]
    root = repo / "experiments/external/rcabench-fse"
    case = "ts5-ts-order-service-stress-svfvxk"
    wanted = {f"{phase}_{kind}.parquet" for phase in ("normal", "abnormal")
              for kind in ("logs", "traces", "metrics", "metrics_histogram", "metrics_sum")}
    prior = json.loads((root / "content-validation-v1/validation.json").read_text())
    members = {}
    with tarfile.open(root / "rcabench-absolute_anomaly.tar.gz", "r|gz") as archive:
        for member in archive:
            parts = Path(member.name).parts
            if len(parts) != 2 or parts[0] != case or parts[1] not in wanted:
                continue
            name = parts[1]
            if not member.isfile() or name in members:
                raise ValueError("invalid development member")
            data = archive.extractfile(member).read()
            checksum = hashlib.sha256(data).hexdigest()
            if checksum != prior["cases"][case][name]["sha256"]:
                raise ValueError("member hash mismatch")
            parquet = pq.ParquetFile(io.BytesIO(data))
            members[name] = {"sha256":checksum, "rows":parquet.metadata.num_rows,
                             "schema":[{"name":field.name,"type":str(field.type)} for field in parquet.schema_arrow]}
            if set(members) == wanted:
                break
    if set(members) != wanted:
        raise ValueError("missing development modality")
    report = {"case_id":case, "scope":"reserved development case only; schemas, not model inputs",
              "members":members, "evaluation_ready":False, "model_calls":0,
              "limitations":"No temporal/log quality, causal-path annotation, observability completeness or population eligibility established. Injection and conclusion files are not evidence inputs.",
              "source_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    output = root / "evidence-schema-development-v1"
    output.mkdir(exist_ok=False)
    (output / "source.py").write_bytes(Path(__file__).read_bytes())
    (output / "schema.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    for name, value in sorted(members.items()):
        print(name, "rows=", value["rows"], "fields=", ", ".join(f["name"] for f in value["schema"]))


if __name__ == "__main__":
    main()
