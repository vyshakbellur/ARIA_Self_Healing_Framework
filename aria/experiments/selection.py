"""Leakage-free population and development/confirmation splits."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass

from aria.benchmark.manifest import CaseManifest, CaseRecord

SELECTION_POLICY_VERSION = "aria.context-selection/v1"
PILOT_QUOTAS = {
    ("RE1", "ob"): 4,
    ("RE1", "tt"): 4,
    ("RE2", "ob"): 6,
    ("RE2", "tt"): 6,
    ("RE3", "ob"): 4,
    ("RE3", "tt"): 4,
}


def _sha256(value: object) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


@dataclass(frozen=True)
class ExperimentSplit:
    schema_version: str
    manifest_sha256: str
    pilot_seed: str
    pilot_quotas: tuple[tuple[tuple[str, str], int], ...]
    calibration_case_ids: tuple[str, ...]
    excluded_cases: tuple[tuple[str, str], ...]
    pilot_case_ids: tuple[str, ...]
    confirmatory_case_ids: tuple[str, ...]
    population_case_ids: tuple[str, ...]
    calibration_sha256: str
    calibration_sha256_by_system: tuple[tuple[str, str], ...]
    pilot_sha256: str
    confirmatory_sha256: str
    population_sha256: str
    split_sha256: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def _balanced_pilot(cases: Sequence[CaseRecord], seed: str) -> tuple[str, ...]:
    chosen = []
    for stratum, quota in PILOT_QUOTAS.items():
        candidates = [case for case in cases if (case.suite, case.system) == stratum]
        selected: list[CaseRecord] = []
        observed_faults = set()
        observed_services = set()
        while len(selected) < quota:
            remaining = [case for case in candidates if case not in selected]
            if not remaining:
                raise ValueError(f"pilot quota cannot be met for {stratum}")
            ranked = sorted(
                remaining,
                key=lambda case: (
                    case.fault in observed_faults,
                    case.root_cause_service in observed_services,
                    hashlib.sha256(f"{seed}|{case.case_id}".encode()).hexdigest(),
                ),
            )
            selected.append(ranked[0])
            observed_faults.add(ranked[0].fault)
            observed_services.add(ranked[0].root_cause_service)
        chosen.extend(case.case_id for case in selected)
    return tuple(sorted(chosen))


def build_primary_experiment_split(
    manifest: CaseManifest,
    *,
    exclusions: Mapping[str, str],
    pilot_seed: str = "aria-context-pilot-v1",
) -> ExperimentSplit:
    """Hold topology calibration out and freeze 28 pilot + 400 confirmation cases."""
    known = {case.case_id for case in manifest.cases}
    if set(exclusions) - known:
        raise ValueError("exclusions contain unknown cases")
    calibration = tuple(
        sorted(
            case.case_id
            for case in manifest.cases
            if case.suite == "RE2" and case.system in {"ob", "tt"} and case.repetition == 1
        )
    )
    population_cases = tuple(
        case
        for case in manifest.cases
        if case.system in {"ob", "tt"}
        and case.case_id not in calibration
        and case.case_id not in exclusions
    )
    if len(calibration) != 60 or len(population_cases) != 428:
        raise ValueError(
            f"unexpected frozen population: calibration={len(calibration)}, "
            f"evaluation={len(population_cases)}"
        )
    pilot = _balanced_pilot(population_cases, pilot_seed)
    population = tuple(sorted(case.case_id for case in population_cases))
    confirmatory = tuple(case_id for case_id in population if case_id not in set(pilot))
    if len(pilot) != 28 or len(confirmatory) != 400 or set(pilot) & set(confirmatory):
        raise ValueError("pilot and confirmatory partitions violate frozen cardinalities")
    frozen_exclusions = tuple(sorted((key, str(value)) for key, value in exclusions.items()))
    hashes = {
        "calibration_sha256": _sha256(
            {
                "schema_version": "aria.trace-calibration-selection/v1",
                "manifest_sha256": manifest.manifest_sha256,
                "case_ids": list(calibration),
            }
        ),
        "pilot_sha256": _sha256(list(pilot)),
        "confirmatory_sha256": _sha256(list(confirmatory)),
        "population_sha256": _sha256(list(population)),
    }
    calibration_sha256_by_system = tuple(
        (
            system,
            _sha256(
                {
                    "schema_version": "aria.trace-calibration-selection/v1",
                    "manifest_sha256": manifest.manifest_sha256,
                    "case_ids": [
                        case_id
                        for case_id in calibration
                        if next(
                            case.system
                            for case in manifest.cases
                            if case.case_id == case_id
                        )
                        == system
                    ],
                }
            ),
        )
        for system in ("ob", "tt")
    )
    body = {
        "schema_version": SELECTION_POLICY_VERSION,
        "manifest_sha256": manifest.manifest_sha256,
        "pilot_seed": pilot_seed,
        "pilot_quotas": sorted((key, value) for key, value in PILOT_QUOTAS.items()),
        "calibration_case_ids": calibration,
        "excluded_cases": frozen_exclusions,
        "pilot_case_ids": pilot,
        "confirmatory_case_ids": confirmatory,
        "population_case_ids": population,
        "calibration_sha256_by_system": calibration_sha256_by_system,
        **hashes,
    }
    return ExperimentSplit(
        schema_version=SELECTION_POLICY_VERSION,
        manifest_sha256=manifest.manifest_sha256,
        pilot_seed=pilot_seed,
        pilot_quotas=tuple(sorted(PILOT_QUOTAS.items())),
        calibration_case_ids=calibration,
        excluded_cases=frozen_exclusions,
        pilot_case_ids=pilot,
        confirmatory_case_ids=confirmatory,
        population_case_ids=population,
        calibration_sha256_by_system=calibration_sha256_by_system,
        **hashes,
        split_sha256=_sha256(body),
    )
