import pandas as pd
import pytest

from scripts.run_canonical_baselines import evaluate, rank_services


def test_metric_projection_preserves_exact_service_identity_and_order():
    assert rank_services(["order_service_cpu", "order_service_mem", "order_latency"],
                         {"order_service", "order"}) == ["order_service", "order"]


@pytest.mark.parametrize("ranks", [[], ["order_extra_cpu"], ["order"]])
def test_invalid_upstream_rank_cannot_be_silently_skipped(ranks):
    with pytest.raises(ValueError):
        rank_services(ranks, {"order"})


def test_algorithm_failure_is_a_terminal_row():
    def broken(*args, **kwargs):
        raise RuntimeError("no usable columns")
    result = evaluate(pd.DataFrame(), 1, "ob", {"order"}, broken)
    assert result["status"] == "algorithm_error"
    assert result["predicted_service"] is None
    assert "no usable columns" in result["error"]


def test_adapter_matches_upstream_baro_and_does_not_mutate_inputs():
    pytest.importorskip("RCAEval", reason="optional benchmark extra not installed")
    from RCAEval.e2e.baro import baro
    frame = pd.DataFrame({"time": [0, 1, 2, 3, 4, 5],
                          "order_cpu": [1., 2., 3., 30., 40., 50.],
                          "cart_cpu": [1., 2., 3., 2., 3., 4.]})
    original = frame.copy(deep=True)
    direct = baro(frame.copy(), inject_time=3, dataset="ob", dk_select_useful=False)
    adapted = evaluate(frame, 3, "ob", {"order", "cart"}, baro)
    assert adapted["ranked_metrics"] == direct["ranks"]
    assert adapted["predicted_service"] == "order"
    pd.testing.assert_frame_equal(frame, original)
