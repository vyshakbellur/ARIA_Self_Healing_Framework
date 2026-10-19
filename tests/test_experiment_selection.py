from collections import Counter

from aria.benchmark.manifest import build_case_manifest
from aria.experiments.selection import PILOT_QUOTAS, build_primary_experiment_split


def synthetic_manifest():
    rows = []
    services = {"ob": "adservice", "tt": "ts-auth-service", "ss": "carts"}
    suites = (("RE1", range(1, 126)), ("RE2", range(1, 91)), ("RE3", range(1, 31)))
    for suite, repetitions in suites:
        for system in ("ob", "ss", "tt"):
            for index, repetition in enumerate(repetitions, 1):
                if suite == "RE2":
                    repetition_number = (index - 1) % 3 + 1
                else:
                    repetition_number = (index - 1) % 5 + 1
                fault = ("cpu", "mem", "disk", "delay", "loss", "socket")[(index - 1) % 6]
                if suite == "RE3":
                    fault = f"f{(index - 1) % 5 + 1}"
                rows.append(
                    {
                        "case": f"{suite.lower()}{system}_{services[system]}_{fault}_{index}",
                        "dataset": f"{suite}-{system.upper()}",
                        "suite": suite,
                        "system": system,
                        "system_name": system,
                        "root_cause_service": services[system],
                        "fault": fault,
                        "repetition": repetition_number,
                        "inject_time": 100,
                        "n_metrics": 1,
                        "has_logs": False,
                        "n_logs": 0,
                        "has_traces": system != "ss",
                        "n_traces": 1 if system != "ss" else 0,
                    }
                )
    return build_case_manifest(
        rows, source_uri="synthetic", source_sha256="a" * 64, require_full_release=True
    )


def test_primary_split_holds_calibration_out_and_keeps_400_confirmatory_cases():
    manifest = synthetic_manifest()
    # Ensure the synthetic exclusions hit eligible OB/TT cases.
    eligible = [
        case.case_id
        for case in manifest.cases
        if case.suite == "RE1" and case.system == "ob"
    ]
    split = build_primary_experiment_split(
        manifest, exclusions={eligible[0]: "invalid", eligible[1]: "invalid"}
    )
    assert len(split.calibration_case_ids) == 60
    assert len(split.population_case_ids) == 428
    assert len(split.pilot_case_ids) == 28
    assert len(split.confirmatory_case_ids) == 400
    assert not set(split.calibration_case_ids) & set(split.population_case_ids)
    assert not set(split.pilot_case_ids) & set(split.confirmatory_case_ids)

    by_id = {case.case_id: case for case in manifest.cases}
    quotas = Counter(
        (by_id[case_id].suite, by_id[case_id].system)
        for case_id in split.pilot_case_ids
    )
    assert quotas == Counter(PILOT_QUOTAS)
