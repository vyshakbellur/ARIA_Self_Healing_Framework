from scripts.analyze_attribution_contract import raw_origin_matches


def test_raw_metric_keeps_status_and_origin_but_not_reference_validity():
    truth = {"root_service": "pricing"}
    assert raw_origin_matches({"status": "incident", "suspected_origin": "pricing",
                               "suspected_commit": "invalid"}, truth)
    assert not raw_origin_matches({"status": "healthy", "suspected_origin": "pricing"}, truth)
    assert not raw_origin_matches({"status": "incident", "suspected_origin": "checkout"}, truth)


def test_missing_or_unknown_is_not_a_healthy_hit():
    truth = {"root_service": None}
    assert raw_origin_matches({"status": "healthy", "suspected_origin": None}, truth)
    assert not raw_origin_matches({}, truth)
    assert not raw_origin_matches({"status": "unknown", "suspected_origin": None}, truth)
