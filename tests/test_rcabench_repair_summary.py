import copy

import pytest

from scripts.audit_rcabench_population import audit_case
from scripts.summarize_rcabench_population import repair_counts
from tests.test_rcabench_population_audit import fixture


def test_untouched_rows_conserve_and_have_no_repair_counts():
    report = audit_case(fixture())
    assert set(repair_counts([report]).values()) == {0}


@pytest.mark.parametrize("field", ["rows", "inside_rows", "unique_span_rows", "exact_duplicate_extra_rows"])
def test_tampered_trace_count_is_rejected(field):
    report = copy.deepcopy(audit_case(fixture()))
    report["trace_coverage"][field] += 1
    with pytest.raises(ValueError):
        repair_counts([report])


def test_tampered_metric_count_is_rejected():
    report = audit_case(fixture())
    report["coverage"]["normal"]["accepted_original_rows"] += 1
    with pytest.raises(ValueError, match="metric conservation"):
        repair_counts([report])
