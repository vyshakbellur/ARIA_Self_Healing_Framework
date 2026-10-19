import json
from pathlib import Path

from aria.benchmark.manifest import case_from_index_row
from aria.experiments.context_treatments import (
    ContextTreatment,
    build_topology_context,
    graph_sha256,
)
from aria.experiments.prompting import build_prompt_artifact
from aria.experiments.runner import (
    GenerationResponse,
    _canonical_candidate,
    run_case_treatments,
    run_treatment,
    write_results_jsonl,
)
from aria.experiments.spec import ModelSpec, build_experiment_spec

FIXTURE = Path(__file__).parent / "fixtures" / "rcaeval_cases_sample.json"
MANIFEST_HASH = "a" * 64
GRAPH = {
    "frontend": {"calls": ["adservice", "cartservice"]},
    "adservice": {"calls": []},
    "cartservice": {"calls": ["checkoutservice"]},
    "checkoutservice": {"calls": []},
}
MODEL = ModelSpec(
    provider="mock",
    model="deterministic-test-model",
    model_digest="sha256:test",
    runtime_version="test-runtime",
    temperature=0.0,
    seed=17,
    max_output_tokens=128,
    top_p=0.9,
    top_k=40,
    context_window=8192,
    think=None,
)


def fixture_case():
    return case_from_index_row(json.loads(FIXTURE.read_text(encoding="utf-8"))[0])


def experiment_spec(*, treatments=tuple(ContextTreatment), graph=GRAPH, phase="pilot"):
    case = fixture_case()
    digest = graph_sha256(graph)
    return build_experiment_spec(
        experiment_id="unit-test",
        protocol_version="test",
        phase=phase,
        manifest_sha256=MANIFEST_HASH,
        selection_sha256="b" * 64,
        selected_case_ids=[case.case_id],
        dataset_repository="test/dataset",
        dataset_revision="revision",
        index_sha256="c" * 64,
        rcaeval_version="1.6.0",
        telemetry_pre_seconds=600,
        telemetry_post_seconds=600,
        telemetry_max_metrics=20,
        telemetry_ranking_method="test",
        telemetry_scale_policy_version="test",
        topology_artifact_sha256_by_system={case.system: "d" * 64},
        graph_sha256_by_system={case.system: digest},
        topology_normalization_sha256_by_system={case.system: "e" * 64},
        shuffle_algorithm_version="test",
        treatment_seed=11,
        treatments=treatments,
        treatment_order_scheme="cyclic-latin-square-v1",
        treatment_order_seed=23,
        one_hop_anchor_policy="top-telemetry-service-v1",
        model=MODEL,
        primary_outcome="service_correct",
        secondary_outcomes=("joint_correct",),
        primary_comparisons=(("faithful", "labels_only"),),
        cluster_key="system-service",
        multiplicity_method="holm",
        bootstrap_iterations=100,
        bootstrap_seed=7,
        inferential_test="cluster-sign-flip-v1",
        aria_git_commit="test",
        aria_source_sha256="f" * 64,
    )


def valid_response(_prompt):
    return json.dumps(
        {
            "root_cause_service": "adservice",
            "fault_type": "cpu",
            "reasoning": "CPU changed at the origin.",
        }
    )


def test_prompt_is_deterministic_and_treatment_blind():
    case = fixture_case()
    context = build_topology_context(GRAPH, ContextTreatment.FAITHFUL)

    first = build_prompt_artifact(case, MANIFEST_HASH, "fixed telemetry", context)
    second = build_prompt_artifact(case, MANIFEST_HASH, "fixed telemetry", context)

    assert first == second
    assert "faithful" not in first.prompt.lower()
    assert case.root_cause_service not in first.prompt.split("## Architecture context")[0]
    assert len(first.prompt_sha256) == 64
    assert len(first.context_sha256) == 64


def test_end_to_end_treatments_share_case_model_and_manifest():
    results = run_case_treatments(
        case=fixture_case(),
        experiment_spec=experiment_spec(),
        telemetry_context="adservice CPU rose from 2 to 90",
        graph=GRAPH,
        model_call=valid_response,
        anchor_service="frontend",
    )

    assert len(results) == 6
    assert {result.manifest_sha256 for result in results} == {MANIFEST_HASH}
    assert {result.case_metadata_sha256 for result in results} == {fixture_case().metadata_sha256}
    assert {result.model_digest for result in results} == {MODEL.model_digest}
    assert {result.execution_order for result in results} == set(range(6))
    one_hop = next(result for result in results if result.treatment == "one_hop")
    assert one_hop.anchor_service == "frontend"
    assert all(result.prompt_sha256 and result.prompt for result in results)
    assert all(result.status == "success" for result in results)
    assert all(result.joint_correct for result in results)
    assert len({result.prompt_sha256 for result in results}) == 6


def test_execute_cases_resume_contract_is_validated():
    from aria.experiments.execution import execute_cases

    case = fixture_case()
    spec = experiment_spec()
    try:
        execute_cases(
            experiment_spec=spec,
            cases=(case,),
            data_root=Path("unused"),
            graphs={case.system: GRAPH},
            model_call=valid_response,
            completed_case_ids=frozenset({"outside-frozen-selection"}),
        )
    except ValueError as error:
        assert "outside the frozen selection" in str(error)
    else:
        raise AssertionError("unknown completed case was accepted")


def test_execute_cases_skips_only_validated_completed_cases():
    from aria.experiments.execution import execute_cases

    case = fixture_case()
    spec = experiment_spec()
    callbacks = []
    results = execute_cases(
        experiment_spec=spec,
        cases=(case,),
        data_root=Path("unused"),
        graphs={case.system: GRAPH},
        model_call=lambda _prompt: callbacks.append("called") or valid_response(_prompt),
        completed_case_ids=frozenset({case.case_id}),
    )
    assert results == ()
    assert callbacks == []


def test_treatment_order_is_randomized_but_reproducible():
    kwargs = dict(
        case=fixture_case(),
        experiment_spec=experiment_spec(),
        telemetry_context="fixed telemetry",
        graph=GRAPH,
        model_call=valid_response,
        anchor_service="frontend",
    )
    first = run_case_treatments(**kwargs)
    second = run_case_treatments(**kwargs)

    assert [row.treatment for row in first] == [row.treatment for row in second]
    assert [row.treatment for row in first] != [item.value for item in ContextTreatment]


def test_invalid_json_is_recorded_and_scored_incorrect():
    result = run_treatment(
        case=fixture_case(),
        experiment_spec=experiment_spec(),
        telemetry_context="fixed telemetry",
        graph=GRAPH,
        treatment=ContextTreatment.FAITHFUL,
        model_call=lambda prompt: "not json",
    )

    assert result.status == "parse_error"
    assert result.service_correct is False
    assert result.fault_type_correct is False
    assert result.raw_response_sha256 is not None


def test_unknown_service_is_a_terminal_parse_error():
    result = run_treatment(
        case=fixture_case(),
        experiment_spec=experiment_spec(),
        telemetry_context="fixed telemetry",
        graph=GRAPH,
        treatment=ContextTreatment.FAITHFUL,
        model_call=lambda prompt: json.dumps(
            {"root_cause_service": "invented", "fault_type": "cpu", "reasoning": "test"}
        ),
    )

    assert result.status == "schema_error"
    assert "not one unambiguous graph service" in result.error


def test_valid_but_wrong_graph_service_is_scored_not_rejected():
    result = run_treatment(
        case=fixture_case(),
        experiment_spec=experiment_spec(),
        telemetry_context="fixed telemetry",
        graph=GRAPH,
        treatment=ContextTreatment.TELEMETRY_ONLY,
        model_call=lambda prompt: json.dumps(
            {"root_cause_service": "frontend", "fault_type": "cpu", "reasoning": "test"}
        ),
    )

    assert result.status == "success"
    assert result.raw_predicted_service == "frontend"
    assert result.predicted_service == "frontend"
    assert result.service_label_adapter == "exact"
    assert result.service_correct is False
    assert result.fault_type_correct is True


def test_ground_truth_must_exist_in_frozen_graph_before_model_call():
    calls = []
    try:
        run_treatment(
            case=fixture_case(),
            experiment_spec=experiment_spec(
                graph={
                    "frontend": {"calls": ["cartservice"]},
                    "cartservice": {"calls": []},
                }
            ),
            telemetry_context="fixed telemetry",
            graph={"frontend": {"calls": ["cartservice"]}, "cartservice": {"calls": []}},
            treatment=ContextTreatment.FAITHFUL,
            model_call=lambda prompt: calls.append(prompt) or valid_response(prompt),
        )
    except ValueError as error:
        assert "absent from graph" in str(error)
    else:
        raise AssertionError("incomplete graph was accepted")
    assert calls == []


def test_rcaeval_metric_label_is_adapted_transparently():
    result = run_treatment(
        case=fixture_case(),
        experiment_spec=experiment_spec(),
        telemetry_context="fixed telemetry",
        graph=GRAPH,
        treatment=ContextTreatment.TELEMETRY_ONLY,
        model_call=lambda prompt: json.dumps(
            {"root_cause_service": "adservice_cpu", "fault_type": "cpu", "reasoning": "test"}
        ),
    )

    assert result.status == "success"
    assert result.raw_predicted_service == "adservice_cpu"
    assert result.predicted_service == "adservice"
    assert result.service_label_adapter == "rcaeval_metric_suffix"
    assert result.joint_correct is True


def test_arbitrary_service_suffix_remains_a_schema_error():
    result = run_treatment(
        case=fixture_case(),
        experiment_spec=experiment_spec(),
        telemetry_context="fixed telemetry",
        graph=GRAPH,
        treatment=ContextTreatment.TELEMETRY_ONLY,
        model_call=lambda prompt: json.dumps(
            {
                "root_cause_service": "adservice_hallucinated",
                "fault_type": "cpu",
                "reasoning": "test",
            }
        ),
    )

    assert result.status == "schema_error"


def test_unique_train_ticket_namespace_can_be_restored_transparently():
    assert _canonical_candidate(
        "auth-service", ("ts-auth-service", "ts-payment-service")
    ) == ("ts-auth-service", "train_ticket_namespace")
    assert _canonical_candidate(
        "payment-service", ("ts-auth-service", "ts-payment-service")
    ) == (
        "ts-payment-service",
        "train_ticket_namespace",
    )


def test_fault_type_outside_frozen_schema_is_rejected():
    result = run_treatment(
        case=fixture_case(),
        experiment_spec=experiment_spec(),
        telemetry_context="fixed telemetry",
        graph=GRAPH,
        treatment=ContextTreatment.FAITHFUL,
        model_call=lambda prompt: json.dumps(
            {"root_cause_service": "adservice", "fault_type": "latency", "reasoning": "test"}
        ),
    )
    assert result.status == "schema_error"
    assert "outside the frozen schema" in result.error


def test_model_exception_is_recorded_and_scored_incorrect():
    def failing_model(_prompt):
        raise TimeoutError("deadline")

    result = run_treatment(
        case=fixture_case(),
        experiment_spec=experiment_spec(),
        telemetry_context="fixed telemetry",
        graph=GRAPH,
        treatment=ContextTreatment.FAITHFUL,
        model_call=failing_model,
    )

    assert result.status == "inference_error"
    assert result.raw_response is None
    assert result.joint_correct is False


def test_output_token_truncation_is_a_terminal_failure():
    result = run_treatment(
        case=fixture_case(),
        experiment_spec=experiment_spec(),
        telemetry_context="fixed telemetry",
        graph=GRAPH,
        treatment=ContextTreatment.FAITHFUL,
        model_call=lambda prompt: GenerationResponse(
            text=valid_response(prompt), done_reason="length"
        ),
    )
    assert result.status == "schema_error"
    assert result.done_reason == "length"
    assert result.joint_correct is False


def test_graph_mismatch_is_rejected_before_model_execution():
    calls = []
    try:
        run_treatment(
            case=fixture_case(),
            experiment_spec=experiment_spec(),
            telemetry_context="fixed telemetry",
            graph={**GRAPH, "extra": {"calls": []}},
            treatment=ContextTreatment.FAITHFUL,
            model_call=lambda prompt: calls.append(prompt) or valid_response(prompt),
        )
    except ValueError as error:
        assert "does not match" in str(error)
    else:
        raise AssertionError("unfrozen graph was accepted")
    assert calls == []


def test_duplicate_treatments_are_rejected_by_experiment_spec():
    try:
        experiment_spec(
            treatments=[ContextTreatment.FAITHFUL, ContextTreatment.FAITHFUL]
        )
    except ValueError as error:
        assert "unique" in str(error)
    else:
        raise AssertionError("duplicate treatment set was accepted")


def test_result_jsonl_is_complete_and_refuses_overwrite(tmp_path):
    result = run_treatment(
        case=fixture_case(),
        experiment_spec=experiment_spec(),
        telemetry_context="fixed telemetry",
        graph=GRAPH,
        treatment=ContextTreatment.FAITHFUL,
        model_call=valid_response,
    )
    destination = tmp_path / "results.jsonl"
    write_results_jsonl(destination, [result])

    loaded = json.loads(destination.read_text(encoding="utf-8"))
    assert loaded == result.to_dict()
    try:
        write_results_jsonl(destination, [result])
    except FileExistsError:
        pass
    else:
        raise AssertionError("result artifact was overwritten")
