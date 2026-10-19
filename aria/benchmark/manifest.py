"""Frozen, auditable case manifests for RCA benchmark experiments."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections.abc import Iterable, Mapping
from dataclasses import asdict, dataclass
from pathlib import Path

CASE_SCHEMA_VERSION = "aria.rca-case/v1"
MANIFEST_SCHEMA_VERSION = "aria.rca-manifest/v1"
SELECTION_SCHEMA_VERSION = "aria.rca-selection/v1"
EXPECTED_SUITE_COUNTS = {"RE1": 375, "RE2": 270, "RE3": 90}
EXPECTED_DATASET_COUNTS = {
    "RE1-OB": 125,
    "RE1-SS": 125,
    "RE1-TT": 125,
    "RE2-OB": 90,
    "RE2-SS": 90,
    "RE2-TT": 90,
    "RE3-OB": 30,
    "RE3-SS": 30,
    "RE3-TT": 30,
}

_KNOWN_SERVICES = {
    "ob": {
        "adservice",
        "cartservice",
        "checkoutservice",
        "currencyservice",
        "emailservice",
        "productcatalogservice",
        "recommendationservice",
    },
    "ss": {"carts", "catalogue", "front-end", "orders", "payment", "user"},
    "tt": {
        "ts-auth-service",
        "ts-order-service",
        "ts-route-service",
        "ts-train-service",
        "ts-travel-service",
    },
}

_SERVICE_ALIASES = {
    ("ob", "front-end"): "frontend",
    ("ss", "frontend"): "front-end",
}

_KNOWN_FAULTS = {
    "cpu",
    "delay",
    "disk",
    "f1",
    "f2",
    "f3",
    "f4",
    "f5",
    "loss",
    "mem",
    "socket",
}


def _canonical_json(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=True,
        allow_nan=False,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")


def _sha256(value: object) -> str:
    return hashlib.sha256(_canonical_json(value)).hexdigest()


def sha256_file(path: str | Path) -> str:
    """Return the SHA-256 digest of a source artifact without loading it at once."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonicalize_service(system: object, service: object) -> str:
    """Map a documented alias to an exact benchmark service identifier."""
    canonical_system = str(system).strip().lower()
    candidate = str(service).strip().lower().replace("_", "-")
    candidate = _SERVICE_ALIASES.get((canonical_system, candidate), candidate)
    known = _KNOWN_SERVICES.get(canonical_system)
    if known is None:
        raise ValueError(f"unknown RCAEval system: {canonical_system!r}")
    if candidate not in known:
        raise ValueError(f"unknown service {candidate!r} for RCAEval system {canonical_system!r}")
    return candidate


@dataclass(frozen=True)
class CaseRecord:
    """Canonical metadata for one benchmark failure case."""

    schema_version: str
    case_id: str
    dataset: str
    suite: str
    system: str
    system_name: str
    root_cause_service: str
    fault: str
    repetition: int
    inject_time: int
    modalities: tuple[str, ...]
    n_metrics: int
    n_logs: int
    n_traces: int
    metadata_sha256: str

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-compatible representation."""
        value = asdict(self)
        value["modalities"] = list(self.modalities)
        return value


@dataclass(frozen=True)
class CaseManifest:
    """Immutable selection of cases shared by every experiment treatment."""

    schema_version: str
    source_uri: str
    source_sha256: str
    cases: tuple[CaseRecord, ...]
    manifest_sha256: str

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-compatible representation."""
        return {
            "schema_version": self.schema_version,
            "source_uri": self.source_uri,
            "source_sha256": self.source_sha256,
            "cases": [case.to_dict() for case in self.cases],
            "manifest_sha256": self.manifest_sha256,
        }

    def write_json(self, path: str | Path) -> None:
        """Persist the manifest without allowing an accidental overwrite."""
        destination = Path(path)
        with destination.open("x", encoding="utf-8") as output:
            json.dump(self.to_dict(), output, indent=2, sort_keys=True)
            output.write("\n")


@dataclass(frozen=True)
class CaseSelection:
    """Content-addressed analysis population with explicit exclusions."""

    schema_version: str
    manifest_sha256: str
    included_case_ids: tuple[str, ...]
    exclusions: tuple[tuple[str, str], ...]
    selection_sha256: str

    def to_dict(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "manifest_sha256": self.manifest_sha256,
            "included_case_ids": list(self.included_case_ids),
            "exclusions": [
                {"case_id": case_id, "reason": reason} for case_id, reason in self.exclusions
            ],
            "selection_sha256": self.selection_sha256,
        }


def _required(row: Mapping[str, object], field: str) -> object:
    if field not in row or row[field] is None or str(row[field]).strip() == "":
        raise ValueError(f"missing required RCAEval index field: {field}")
    return row[field]


def case_from_index_row(row: Mapping[str, object]) -> CaseRecord:
    """Convert one canonical RCAEval ``cases.parquet`` row."""
    case_id = str(_required(row, "case")).strip()
    if Path(case_id).name != case_id or case_id in {".", ".."}:
        raise ValueError(f"unsafe RCAEval case identifier: {case_id!r}")
    dataset = str(_required(row, "dataset")).strip().upper()
    suite = str(_required(row, "suite")).strip().upper()
    system = str(_required(row, "system")).strip().lower()
    system_name = str(_required(row, "system_name")).strip()
    root_cause_service = canonicalize_service(system, _required(row, "root_cause_service"))
    fault = str(_required(row, "fault")).strip().lower()
    if fault not in _KNOWN_FAULTS:
        raise ValueError(f"unknown RCAEval fault type: {fault!r}")
    if dataset != f"{suite}-{system.upper()}":
        raise ValueError(
            f"inconsistent dataset/suite/system for {case_id!r}: {dataset!r}, {suite!r}, {system!r}"
        )

    repetition = int(_required(row, "repetition"))
    inject_time = int(_required(row, "inject_time"))
    n_metrics = int(_required(row, "n_metrics"))
    n_logs = int(row.get("n_logs", 0) or 0)
    n_traces = int(row.get("n_traces", 0) or 0)
    has_logs = bool(row.get("has_logs", False))
    has_traces = bool(row.get("has_traces", False))

    if repetition < 1 or inject_time <= 0 or n_metrics <= 0:
        raise ValueError(f"invalid numeric metadata for RCAEval case {case_id!r}")
    if has_logs != (n_logs > 0):
        raise ValueError(f"inconsistent log availability for RCAEval case {case_id!r}")
    if has_traces != (n_traces > 0):
        raise ValueError(f"inconsistent trace availability for RCAEval case {case_id!r}")

    modalities = ["metrics"]
    if has_logs:
        modalities.append("logs")
    if has_traces:
        modalities.append("traces")

    metadata = {
        "schema_version": CASE_SCHEMA_VERSION,
        "case_id": case_id,
        "dataset": dataset,
        "suite": suite,
        "system": system,
        "system_name": system_name,
        "root_cause_service": root_cause_service,
        "fault": fault,
        "repetition": repetition,
        "inject_time": inject_time,
        "modalities": modalities,
        "n_metrics": n_metrics,
        "n_logs": n_logs,
        "n_traces": n_traces,
    }
    return CaseRecord(**metadata, metadata_sha256=_sha256(metadata))


def build_case_manifest(
    rows: Iterable[Mapping[str, object]],
    *,
    source_uri: str,
    source_sha256: str,
    require_full_release: bool = False,
) -> CaseManifest:
    """Build and validate a stable manifest from canonical index rows."""
    if len(source_sha256) != 64 or any(c not in "0123456789abcdef" for c in source_sha256):
        raise ValueError("source_sha256 must be a lowercase hexadecimal SHA-256 digest")

    cases = tuple(sorted((case_from_index_row(row) for row in rows), key=lambda c: c.case_id))
    case_ids = [case.case_id for case in cases]
    if len(case_ids) != len(set(case_ids)):
        raise ValueError("duplicate case identifiers in RCAEval index")
    if not cases:
        raise ValueError("RCAEval manifest cannot be empty")

    suite_counts = {
        suite: sum(case.suite == suite for case in cases) for suite in EXPECTED_SUITE_COUNTS
    }
    if require_full_release and suite_counts != EXPECTED_SUITE_COUNTS:
        raise ValueError(
            f"unexpected RCAEval suite counts: {suite_counts}; expected {EXPECTED_SUITE_COUNTS}"
        )
    dataset_counts = {
        dataset: sum(case.dataset == dataset for case in cases)
        for dataset in EXPECTED_DATASET_COUNTS
    }
    if require_full_release and dataset_counts != EXPECTED_DATASET_COUNTS:
        raise ValueError(
            f"unexpected RCAEval dataset counts: {dataset_counts}; "
            f"expected {EXPECTED_DATASET_COUNTS}"
        )

    hash_body = {
        "schema_version": MANIFEST_SCHEMA_VERSION,
        "source_uri": source_uri,
        "source_sha256": source_sha256,
        "cases": [case.to_dict() for case in cases],
    }
    return CaseManifest(
        schema_version=MANIFEST_SCHEMA_VERSION,
        source_uri=source_uri,
        source_sha256=source_sha256,
        cases=cases,
        manifest_sha256=_sha256(hash_body),
    )


def build_case_selection(manifest: CaseManifest, exclusions: Mapping[str, str]) -> CaseSelection:
    """Freeze a denominator while retaining every exclusion and rationale."""
    known_ids = {case.case_id for case in manifest.cases}
    unknown = set(exclusions) - known_ids
    if unknown:
        raise ValueError(f"exclusions reference unknown cases: {sorted(unknown)}")
    if any(not str(reason).strip() for reason in exclusions.values()):
        raise ValueError("every case exclusion requires a non-empty reason")
    frozen_exclusions = tuple(
        sorted((case_id, str(reason).strip()) for case_id, reason in exclusions.items())
    )
    included = tuple(case.case_id for case in manifest.cases if case.case_id not in exclusions)
    if not included:
        raise ValueError("case selection cannot exclude the entire manifest")
    body = {
        "schema_version": SELECTION_SCHEMA_VERSION,
        "manifest_sha256": manifest.manifest_sha256,
        "included_case_ids": list(included),
        "exclusions": [
            {"case_id": case_id, "reason": reason} for case_id, reason in frozen_exclusions
        ],
    }
    return CaseSelection(
        schema_version=SELECTION_SCHEMA_VERSION,
        manifest_sha256=manifest.manifest_sha256,
        included_case_ids=included,
        exclusions=frozen_exclusions,
        selection_sha256=_sha256(body),
    )


def load_rcaeval_parquet_manifest(
    path: str | Path,
    *,
    source_uri: str,
    require_full_release: bool = False,
) -> CaseManifest:
    """Load the official RCAEval case index through an optional pandas dependency."""
    try:
        import pandas as pd
    except ImportError as error:  # pragma: no cover - environment-specific
        raise RuntimeError("reading cases.parquet requires the 'benchmark' dependencies") from error

    source_path = Path(path)
    frame = pd.read_parquet(source_path)
    return build_case_manifest(
        frame.to_dict(orient="records"),
        source_uri=source_uri,
        source_sha256=sha256_file(source_path),
        require_full_release=require_full_release,
    )


def main() -> None:
    """Build a publication-facing manifest from the official case index."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path, help="Path to official cases.parquet")
    parser.add_argument("output", type=Path, help="New manifest JSON path")
    parser.add_argument("--source-uri", required=True)
    parser.add_argument("--allow-partial", action="store_true")
    arguments = parser.parse_args()

    manifest = load_rcaeval_parquet_manifest(
        arguments.index,
        source_uri=arguments.source_uri,
        require_full_release=not arguments.allow_partial,
    )
    manifest.write_json(arguments.output)
    print(
        f"wrote {len(manifest.cases)} cases to {arguments.output} "
        f"(manifest_sha256={manifest.manifest_sha256})"
    )


if __name__ == "__main__":
    main()
