from pathlib import Path

import aria.benchmark as benchmark


def _make_cases(tmp_path: Path, *names: str) -> None:
    for name in names:
        (tmp_path / name).mkdir()


def _loaded_case(case_dir: Path):
    service = benchmark.extract_ground_truth_service(case_dir.name)
    endpoint = f"/api/{service}"
    snapshot = {
        endpoint: {
            "_service_name": service,
            "statuses": {"200": 1.0},
            "avg_time_ms": 10,
            "avg_time_stddev": 1,
            "tpm": 10,
            "tpm_stddev": 1,
            "slow_ratio_3s": 0,
            "_cpu_usage": 1,
            "_memory_usage": 1,
        }
    }
    return snapshot, snapshot


def _anomaly_for(snapshot, _baseline):
    endpoint = next(iter(snapshot))
    service = snapshot[endpoint]["_service_name"]
    if service == "cartservice":
        return []
    return [{"endpoint": endpoint, "severity_score": 1.0, "signals": {}}]


def test_e3_runs_detection_and_counts_every_case_including_failures(tmp_path, monkeypatch):
    _make_cases(
        tmp_path,
        "re1ob_adservice_cpu_1",
        "re1ob_cartservice_cpu_1",
        "re1ob_checkoutservice_cpu_1",
    )
    monkeypatch.setattr(benchmark, "load_case_data", _loaded_case)
    monkeypatch.setattr(benchmark, "detect_anomalies", _anomaly_for)

    def fake_llm(*, current_snapshot, **_kwargs):
        service = current_snapshot[next(iter(current_snapshot))]["_service_name"]
        if service == "checkoutservice":
            raise RuntimeError("model unavailable")
        return {"root_cause_service": service, "fault_type": "CPU", "latency_ms": 5}

    monkeypatch.setattr(benchmark, "llm_analyze_root_cause", fake_llm)

    results = benchmark.run_experiments(str(tmp_path), ["E3"])

    assert results["summary"]["rca_llm_evaluated"] == 3
    assert results["summary"]["rca_llm_service_ac_at_1"] == 33.3
    assert results["summary"]["rca_llm_status_counts"] == {
        "success": 1,
        "not_detected": 1,
        "inference_error": 1,
    }
    assert len(results["cases"]) == 3
    assert all("rca_llm_status" in case for case in results["cases"])


def test_e2_does_not_treat_correct_fault_as_correct_service(tmp_path, monkeypatch):
    _make_cases(tmp_path, "re1ob_adservice_cpu_1")

    def loaded_wrong_service(_case_dir):
        snapshot = {"/api/cart": {"_service_name": "cartservice"}}
        return snapshot, snapshot

    monkeypatch.setattr(benchmark, "load_case_data", loaded_wrong_service)
    monkeypatch.setattr(
        benchmark,
        "detect_anomalies",
        lambda snapshot, baseline: [
            {"endpoint": "/api/cart", "severity_score": 1.0, "signals": {}}
        ],
    )
    monkeypatch.setattr(
        benchmark,
        "analyze_root_cause",
        lambda anomaly, snapshot, graph: {
            "endpoint": "/api/cart",
            "root_causes": [{"category": "cpu"}],
        },
    )

    results = benchmark.run_experiments(str(tmp_path), ["E2"])

    assert results["summary"]["rca_rule_evaluated"] == 1
    assert results["summary"]["rca_rule_service_ac_at_1"] == 0.0
    assert results["summary"]["rca_rule_fault_type_accuracy"] == 100.0
    assert results["summary"]["rca_rule_joint_accuracy"] == 0.0
    assert results["cases"][0]["rca_rule_correct"] is False


def test_data_load_error_is_a_terminal_incorrect_outcome(tmp_path, monkeypatch):
    _make_cases(tmp_path, "re1ss_carts_mem_1")
    monkeypatch.setattr(benchmark, "load_case_data", lambda case_dir: (None, None))

    results = benchmark.run_experiments(str(tmp_path), ["E2", "E3"])

    assert results["summary"]["rca_rule_evaluated"] == 1
    assert results["summary"]["rca_llm_evaluated"] == 1
    assert results["summary"]["rca_rule_status_counts"] == {"load_error": 1}
    assert results["summary"]["rca_llm_status_counts"] == {"load_error": 1}
    assert results["cases"][0]["data_status"] == "load_error"
