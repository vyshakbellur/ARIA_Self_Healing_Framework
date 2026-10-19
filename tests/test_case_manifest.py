import json
from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest

from aria.benchmark.manifest import (
    EXPECTED_DATASET_COUNTS,
    EXPECTED_SUITE_COUNTS,
    build_case_manifest,
    build_case_selection,
    canonicalize_service,
    load_rcaeval_parquet_manifest,
)

FIXTURE = Path(__file__).parent / "fixtures" / "rcaeval_cases_sample.json"
SOURCE_HASH = "0" * 64


def fixture_rows():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def build_fixture_manifest(rows=None):
    return build_case_manifest(
        fixture_rows() if rows is None else rows,
        source_uri="tests/fixtures/rcaeval_cases_sample.json",
        source_sha256=SOURCE_HASH,
    )


def test_fixture_covers_every_suite_and_system():
    manifest = build_fixture_manifest()

    assert len(manifest.cases) == 9
    assert {(case.suite, case.system) for case in manifest.cases} == {
        (suite, system) for suite in ("RE1", "RE2", "RE3") for system in ("ob", "ss", "tt")
    }


def test_manifest_is_order_independent_and_content_addressed():
    rows = fixture_rows()

    forward = build_fixture_manifest(rows)
    reverse = build_fixture_manifest(reversed(rows))

    assert forward == reverse
    assert len(forward.manifest_sha256) == 64
    assert all(len(case.metadata_sha256) == 64 for case in forward.cases)


def test_case_records_are_frozen():
    case = build_fixture_manifest().cases[0]

    with pytest.raises(FrozenInstanceError):
        case.fault = "mem"


def test_manifest_refuses_overwrite(tmp_path):
    destination = tmp_path / "manifest.json"
    manifest = build_fixture_manifest()
    manifest.write_json(destination)

    with pytest.raises(FileExistsError):
        manifest.write_json(destination)


def test_case_selection_freezes_inclusions_and_exclusion_reasons():
    manifest = build_fixture_manifest()
    excluded = manifest.cases[0].case_id
    selection = build_case_selection(manifest, {excluded: "invalid injection time"})

    assert len(selection.included_case_ids) == len(manifest.cases) - 1
    assert excluded not in selection.included_case_ids
    assert selection.exclusions == ((excluded, "invalid injection time"),)
    assert len(selection.selection_sha256) == 64


def test_case_selection_rejects_unknown_or_unexplained_exclusions():
    manifest = build_fixture_manifest()
    with pytest.raises(ValueError, match="unknown cases"):
        build_case_selection(manifest, {"not-a-case": "reason"})
    with pytest.raises(ValueError, match="non-empty reason"):
        build_case_selection(manifest, {manifest.cases[0].case_id: ""})


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("root_cause_service", "not-a-service", "unknown service"),
        ("fault", "mystery", "unknown RCAEval fault"),
        ("inject_time", 0, "invalid numeric metadata"),
        ("has_logs", False, "inconsistent log availability"),
    ],
)
def test_manifest_fails_closed_on_invalid_canonical_metadata(field, value, message):
    rows = fixture_rows()
    rows[3][field] = value

    with pytest.raises(ValueError, match=message):
        build_fixture_manifest(rows)


def test_manifest_rejects_duplicate_case_ids():
    rows = fixture_rows()
    rows.append(dict(rows[0]))

    with pytest.raises(ValueError, match="duplicate case identifiers"):
        build_fixture_manifest(rows)


def test_manifest_rejects_path_traversal_case_id():
    rows = fixture_rows()
    rows[0]["case"] = "../re1ob_adservice_cpu_1"

    with pytest.raises(ValueError, match="unsafe RCAEval case identifier"):
        build_fixture_manifest(rows)


def test_full_release_gate_rejects_partial_fixture():
    with pytest.raises(ValueError, match="unexpected RCAEval suite counts"):
        build_case_manifest(
            fixture_rows(),
            source_uri=str(FIXTURE),
            source_sha256=SOURCE_HASH,
            require_full_release=True,
        )


def test_aliases_are_explicit_and_unknown_values_fail_closed():
    assert canonicalize_service("ss", "frontend") == "front-end"
    assert canonicalize_service("tt", "ts_order_service") == "ts-order-service"
    with pytest.raises(ValueError, match="unknown service"):
        canonicalize_service("ob", "service")


def test_official_index_contract_when_path_is_supplied():
    """Set RCAEVAL_CASE_INDEX to exercise the release artifact in CI or locally."""
    import os

    index_path = os.environ.get("RCAEVAL_CASE_INDEX")
    if not index_path:
        pytest.skip("RCAEVAL_CASE_INDEX is not configured")

    manifest = load_rcaeval_parquet_manifest(
        index_path,
        source_uri="https://huggingface.co/datasets/phamquiluan/RCAEval/cases.parquet",
        require_full_release=True,
    )
    assert len(manifest.cases) == sum(EXPECTED_SUITE_COUNTS.values())
    assert len(manifest.cases) == sum(EXPECTED_DATASET_COUNTS.values())
    assert manifest.source_sha256
