import io
import pyarrow as pa
import pyarrow.parquet as pq
from scripts.validate_rcabench_archive import check_file


def parquet_bytes(values):
    stream = io.BytesIO()
    pq.write_table(pa.table({"value":pa.array(values,type=pa.float64())}),stream)
    return stream.getvalue()


def test_valid_and_empty_parquet_are_distinguished():
    assert check_file("metrics.parquet",parquet_bytes([1.,2.]))["status"] == "nonempty"
    assert check_file("logs.parquet",parquet_bytes([]))["status"] == "empty_parquet"


def test_truncated_parquet_is_reported_as_unreadable():
    assert check_file("metrics.parquet",parquet_bytes([1.])[:-12])["status"] == "unreadable"


def test_invalid_json_does_not_abort_the_entire_audit():
    assert check_file("injection.json",b"{broken")["status"] == "unreadable"


def test_ground_truth_contract_is_detected_without_serializing_labels():
    value = check_file("injection.json",b'{"ground_truth":{"service":"secret-service"}}')
    assert value["has_ground_truth_service"] is True
    assert "secret-service" not in str(value)
