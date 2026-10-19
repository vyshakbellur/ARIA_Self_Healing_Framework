"""Read-only data diagnosis of all failed semantic cases; no preprocessing fixes."""
import hashlib
import io
import json
import tarfile
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path

import pyarrow.parquet as pq

from scripts.rcabench_semantic_contracts import windows
from scripts.audit_rcabench_population import atomic_json

REQUIRED = {"env.json", "normal_metrics.parquet", "abnormal_metrics.parquet", "normal_traces.parquet"}


def duplicate_diagnosis(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[(row["trace_id"], row["span_id"])].append(row)
    duplicates = [g for g in groups.values() if len(g) > 1]
    changed = Counter()
    full_identical = graph_identical = 0
    for group in duplicates:
        fields = {k for row in group for k in row}
        differences = {k for k in fields if len({repr(r.get(k)) for r in group}) > 1}
        changed.update(differences)
        full_identical += not differences
        graph_identical += not (differences & {"service_name", "parent_span_id"})
    return {"duplicate_keys": len(duplicates), "extra_rows": sum(len(g)-1 for g in duplicates),
            "all_fields_identical_keys": full_identical, "graph_identity_identical_keys": graph_identical,
            "graph_identity_conflicting_keys": len(duplicates)-graph_identical,
            "differing_fields_counts": dict(changed)}


def diagnose(contents):
    bounds = windows(json.loads(contents["env.json"]))
    result = {"windows": {k: [v.isoformat() for v in b] for k, b in bounds.items()}, "modalities": {}}
    for name in sorted(REQUIRED - {"env.json"}):
        trace = name == "normal_traces.parquet"
        table = pq.read_table(io.BytesIO(contents[name]), columns=None if trace else ["time"])
        times = table["time"].to_pylist()
        start, end = bounds[name.split("_")[0]]
        counts = Counter()
        for t in times:
            if t is None or t.tzinfo is None:
                counts["invalid"] += 1
            elif t < start:
                counts["before_start"] += 1
            elif t == end:
                counts["exact_end"] += 1
            elif t > end:
                counts["after_end"] += 1
            else:
                counts["inside"] += 1
        detail = {"rows": len(times), "time_partition": dict(counts)}
        if trace:
            rows = table.to_pylist()
            detail["duplicates_all_rows"] = duplicate_diagnosis(rows)
            inside = [r for r in rows if r["time"] is not None and start <= r["time"] < end]
            detail["duplicates_inside_window"] = duplicate_diagnosis(inside)
        result["modalities"][name] = detail
    return result


def main():
    root = Path(__file__).resolve().parents[1] / "experiments/external/rcabench-fse"
    summary = json.loads((root / "population-semantic-summary-v1/summary.json").read_text())
    targets = {c for ids in summary["errors"].values() for c in ids}
    prior = json.loads((root / "content-validation-v1/validation.json").read_text())
    output = root / "error-diagnosis-v1"
    output.mkdir(exist_ok=False)
    (output / "cases").mkdir()
    (output / "diagnostic_source.py").write_text(Path(__file__).read_text())
    state = {"state": "running", "expected_cases": len(targets), "completed_cases": 0,
             "started_at": datetime.now(UTC).isoformat(), "diagnosis_only": True}
    atomic_json(output / "status.json", state)
    done, active, contents = set(), None, {}
    try:
        with tarfile.open(root / "rcabench-absolute_anomaly.tar.gz", "r|gz") as archive:
            for member in archive:
                parts = Path(member.name).parts
                if member.isdir() or len(parts) != 2 or parts[0] not in targets:
                    continue
                case, name = parts
                if name not in REQUIRED:
                    continue
                if active != case:
                    if contents:
                        raise ValueError("noncontiguous required inputs")
                    active = case
                if case in done or name in contents:
                    raise ValueError("duplicate diagnostic member")
                data = archive.extractfile(member).read()
                if hashlib.sha256(data).hexdigest() != prior["cases"][case][name]["sha256"]:
                    raise ValueError("input hash mismatch")
                contents[name] = data
                if set(contents) == REQUIRED:
                    report = diagnose(contents)
                    report.update(case_id=case, member_sha256={n: hashlib.sha256(d).hexdigest() for n, d in contents.items()})
                    atomic_json(output / "cases" / f"{case}.json", report)
                    done.add(case)
                    contents = {}
                    state.update(completed_cases=len(done), updated_at=datetime.now(UTC).isoformat())
                    atomic_json(output / "status.json", state)
                    if done == targets:
                        break
        if done != targets:
            raise ValueError("incomplete diagnosis")
        state.update(state="complete", finished_at=datetime.now(UTC).isoformat())
    except Exception as error:
        state.update(state="failed", error=f"{type(error).__name__}: {error}")
        raise
    finally:
        atomic_json(output / "status.json", state)


if __name__ == "__main__":
    main()
