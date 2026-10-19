"""Summarize a completed semantic audit without selecting evaluation cases."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def repair_counts(rows):
    """Validate conservation before aggregating successful v2 case records."""
    totals = Counter()
    for row in rows:
        trace = row["trace_coverage"]
        if trace["rows"] != trace["inside_rows"] + trace["exact_end_boundary_rows"]:
            raise ValueError("trace window conservation mismatch")
        if trace["inside_rows"] != trace["unique_span_rows"] + trace["exact_duplicate_extra_rows"]:
            raise ValueError("trace duplicate conservation mismatch")
        if sum(g["original_rows"] - 1 for g in trace["duplicate_groups"]) != trace["exact_duplicate_extra_rows"]:
            raise ValueError("trace duplicate multiplicity mismatch")
        totals["normal_trace_exact_end_rows"] += trace["exact_end_boundary_rows"]
        totals["normal_trace_exact_duplicate_extra_rows"] += trace["exact_duplicate_extra_rows"]
        totals["cases_with_exact_duplicate_spans"] += bool(trace["exact_duplicate_extra_rows"])
        for phase in ("normal", "abnormal"):
            coverage = row["coverage"][phase]
            audit = coverage["audit_rows_by_reason"]
            if coverage["rows"] != coverage["accounted_original_rows"] or coverage["rows"] != coverage["accepted_original_rows"] + sum(audit.values()):
                raise ValueError("metric conservation mismatch")
            if coverage["inside_rows"] + audit["exact_end_boundary"] != coverage["rows"]:
                raise ValueError("metric window conservation mismatch")
            totals[f"{phase}_metric_exact_end_rows"] += audit["exact_end_boundary"]
    return dict(totals)


def main():
    repo = Path(__file__).resolve().parents[1]
    root = repo / "experiments/external/rcabench-fse"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-directory", type=Path, default=root / "population-semantic-v2")
    parser.add_argument("--output-directory", type=Path, default=root / "population-semantic-summary-v2")
    args = parser.parse_args()
    run = args.run_directory.resolve()
    status = json.loads((run / "status.json").read_text())
    prior = json.loads((root / "content-validation-v1/validation.json").read_text())
    if status["state"] != "complete":
        raise ValueError("audit incomplete")
    if status["prior_validation_sha256"] != prior["validation_sha256"]:
        raise ValueError("prior validation identity mismatch")
    for name, expected in status["source_sha256"].items():
        if digest((run / name).read_bytes()) != expected:
            raise ValueError("source snapshot mismatch")
    files = sorted((run / "cases").glob("*.json"))
    rows = [json.loads(path.read_text()) for path in files]
    if len(rows) != len(prior["cases"]) or {r["case_id"] for r in rows} != set(prior["cases"]):
        raise ValueError("case population mismatch")
    for row in rows:
        for name, expected in row["member_sha256"].items():
            if prior["cases"][row["case_id"]][name]["sha256"] != expected:
                raise ValueError("input member hash mismatch")
    counts = Counter(r["state"] for r in rows)
    if dict(counts) != status["status_counts"]:
        raise ValueError("status count mismatch")
    passed = [r for r in rows if r["state"] == "contracts_passed"]
    errors = {}
    for row in rows:
        if row["state"] == "contract_error":
            errors.setdefault(row["error"], []).append(row["case_id"])
    report = {"state": "complete", "case_count": len(rows), "status_counts": dict(counts),
              "errors": errors, "error_counts": {k: len(v) for k, v in errors.items()},
              "passing_cases_label_candidate_mismatch": sum(not r["labels_within_candidates"] for r in passed),
              "passing_cases_zero_comparable_series": sum(r["comparable_series"] == 0 for r in passed),
              "passing_cases_zero_trace_edges": sum(r["trace_edges"] == 0 for r in passed),
              "passing_cases_with_untraced_candidates": sum(r["untraced_metric_candidates"] > 0 for r in passed),
              "population_frozen_for_evaluation": False, "evaluation_results": False,
              "interpretation": "Contract pass is not evaluation eligibility. Errors preserve cases; no exclusions or diagnostic scores. Coverage statistics apply only to passing cases; fail-fast errors can mask additional issues.",
              "case_record_sha256": {p.name: digest(p.read_bytes()) for p in files},
              "status_sha256": digest((run / "status.json").read_bytes()),
              "summarizer_sha256": digest(Path(__file__).read_bytes())}
    if status.get("preprocessing_policy") == "half-open-exact-end-audit_full-field-exact-span-dedup/v2":
        report["repair_counts_passing_cases_only"] = repair_counts(passed)
    report["summary_sha256"] = digest(json.dumps(report, sort_keys=True, separators=(",", ":")).encode())
    output = args.output_directory.resolve()
    output.mkdir(exist_ok=False)
    (output / "summarizer_source.py").write_text(Path(__file__).read_text())
    (output / "summary.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("errors", "case_record_sha256")}, indent=2))


if __name__ == "__main__":
    main()
