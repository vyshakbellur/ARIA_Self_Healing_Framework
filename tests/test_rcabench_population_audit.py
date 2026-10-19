import io
import json
from datetime import UTC, datetime

import pyarrow as pa
import pyarrow.parquet as pq

from scripts.audit_rcabench_population import audit_case, safe_audit_case


def parquet(rows):
    buffer = io.BytesIO()
    pq.write_table(pa.Table.from_pylist(rows), buffer)
    return buffer.getvalue()


def fixture():
    normal = datetime.fromtimestamp(1, UTC)
    abnormal = datetime.fromtimestamp(11, UTC)
    return {"env.json": json.dumps(dict(NORMAL_START="0", NORMAL_END="10", ABNORMAL_START="10", ABNORMAL_END="20")).encode(),
            "injection.json": b'{"ground_truth":{"service":["secret-label"]}}',
            "normal_metrics.parquet": parquet([dict(time=normal, service_name="svc", metric="cpu", value=1.0)]),
            "abnormal_metrics.parquet": parquet([dict(time=abnormal, service_name="svc", metric="cpu", value=2.0)]),
            "normal_traces.parquet": parquet([dict(time=normal, service_name="svc", trace_id="t", span_id="s", parent_span_id="")])}


def test_audit_reports_coverage_without_serializing_labels():
    report = audit_case(fixture())
    assert report["state"] == "contracts_passed"
    assert report["comparable_series"] == 1
    assert report["labels_within_candidates"] is False
    assert "secret-label" not in json.dumps(report)
    assert report["coverage"]["normal"]["accounted_original_rows"] == 1
    assert report["evaluation_ready"] is False


def test_missing_inputs_are_retained_as_case_error():
    report = safe_audit_case({})
    assert report["state"] == "contract_error"
    assert report["error_type"] == "ValueError"


def test_postfault_trace_is_not_used_for_topology():
    contents = fixture()
    contents["normal_traces.parquet"] = parquet([dict(time=datetime.fromtimestamp(11, UTC), service_name="svc", trace_id="t", span_id="s", parent_span_id="")])
    report = safe_audit_case(contents)
    assert report["state"] == "contract_error"
    assert "outside" in report["error"]
