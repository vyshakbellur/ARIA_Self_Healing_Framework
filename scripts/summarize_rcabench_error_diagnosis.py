"""Generate an evidence-backed report after the targeted diagnosis completes."""
import hashlib
import json
from collections import Counter
from pathlib import Path


def main():
    root = Path(__file__).resolve().parents[1] / "experiments/external/rcabench-fse"
    run = root / "error-diagnosis-v1"
    status = json.loads((run / "status.json").read_text())
    previous = json.loads((root / "population-semantic-summary-v1/summary.json").read_text())
    targets = {c for ids in previous["errors"].values() for c in ids}
    files = sorted((run / "cases").glob("*.json"))
    rows = [json.loads(f.read_text()) for f in files]
    if status["state"] != "complete" or len(rows) != len(targets) or {r["case_id"] for r in rows} != targets:
        raise ValueError("targeted diagnosis incomplete")
    totals, case_counts = {}, {}
    duplicates = Counter()
    differing = Counter()
    duplicate_cases = []
    for name in ("normal_metrics.parquet", "abnormal_metrics.parquet", "normal_traces.parquet"):
        totals[name], case_counts[name] = Counter(), Counter()
        for row in rows:
            counts = row["modalities"][name]["time_partition"]
            totals[name].update(counts)
            case_counts[name].update({k: 1 for k, v in counts.items() if v and k != "inside"})
    for row in rows:
        detail = row["modalities"]["normal_traces.parquet"]["duplicates_inside_window"]
        duplicates.update({k: v for k, v in detail.items() if isinstance(v, int)})
        differing.update(detail["differing_fields_counts"])
        if detail["duplicate_keys"]:
            duplicate_cases.append({"case_id": row["case_id"], **detail})
    result = {"diagnosed_cases": len(rows), "time_row_totals": {k: dict(v) for k,v in totals.items()},
              "cases_with_time_issue": {k: dict(v) for k,v in case_counts.items()},
              "inside_window_duplicate_totals": dict(duplicates), "duplicate_differing_fields": dict(differing),
              "duplicate_cases": duplicate_cases,
              "case_file_sha256": {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in files},
              "production_preprocessing_changed": False, "cases_excluded": 0}
    result["summary_sha256"] = hashlib.sha256(json.dumps(result, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    with (run / "summary.json").open("x") as out:
        out.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
    lines = ["# Diagnosis of external semantic-audit errors", "",
             f"Completed targeted diagnosis of all {len(rows)} failed cases. No preprocessing rules or raw data were changed; no cases were excluded.", "",
             "## Window failures", "",
             "| Input | Rows before start | Rows exactly at end | Rows after end | Invalid times |",
             "|---|---:|---:|---:|---:|"]
    for name, counts in totals.items():
        lines.append(f"| {name} | {counts['before_start']} | {counts['exact_end']} | {counts['after_end']} | {counts['invalid']} |")
    lines += ["", "Pinned `rcabench-platform-feat-fse26.zip`, `cli/prepare_inputs.py:206`, uses inclusive `BETWEEN` for trace extraction. Its SHA-256 is `3a892d368fd280b353be5f400eb415ec395b00367dc2c4d493f7434863746284`. ARIA's declared normal window is half-open, so a span exactly at the end is not pre-fault evidence.", "",
              "Recommended change: partition timestamps explicitly, retaining out-of-window rows in an audit record. Never use end-boundary spans in pre-fault topology. Do not generalize a boundary explanation to any non-boundary violations.", "",
              "## Duplicate span identities", "",
              f"Inside-window repeated keys: {duplicates['duplicate_keys']}; extra rows: {duplicates['extra_rows']}.",
              f"All-field-identical keys: {duplicates['all_fields_identical_keys']}; topology-identity-conflicting keys: {duplicates['graph_identity_conflicting_keys']}.",
              "Differing field counts: `" + json.dumps(dict(differing), sort_keys=True) + "`.", "",
              "Recommended change: collapse only verified all-field-identical repeats for topology construction while retaining original multiplicity. Do not silently choose between conflicting service/parent identities. The exporting path alone does not establish why repetitions were recorded.", "",
              "## Verification before evaluation", "",
              "Add boundary, conservation, exact-repeat and conflicting-repeat regression tests. Preserve the original 139 errors and run a versioned re-audit before freezing eligibility. These are diagnosis findings, not evidence of RCA accuracy or publication readiness.", "",
              "Per-case counts and hashes are in `summary.json` and `cases/`. The diagnostic source is preserved in `diagnostic_source.py`."]
    with (run / "README.md").open("x") as out:
        out.write("\n".join(lines) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k not in ("case_file_sha256", "duplicate_cases")}, indent=2))


if __name__ == "__main__":
    main()
