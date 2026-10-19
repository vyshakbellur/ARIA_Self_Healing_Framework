from copy import deepcopy
import pytest
from aria.investigation.executable_pair import execute
from aria.investigation.pair_claims import score_claims


@pytest.mark.parametrize("producer,validator,origin,quantity,p_ok,v_ok", [
    ("negative", "normal", "producer", -2, False, True),
    ("normal", "inverted", "validator", 2, True, False)])
def test_truth_and_no_answer_repair(producer, validator, origin, quantity, p_ok, v_ok):
    packet = execute(producer, validator)["packet"]
    answer = dict(origin=origin, observed_quantity=quantity, validator_accepted=False,
        producer_matches_requested_quantity=p_ok, validator_decision_matches_positive_quantity_rule=v_ok)
    assert score_claims(answer, packet)["claims_correct"]
    assert score_claims(answer, packet)["origin_self_consistent"]
    answer["origin"] = "unknown"
    original = deepcopy(answer)
    assert not score_claims(answer, packet)["origin_self_consistent"]
    assert answer == original
    answer["observed_quantity"] = 999
    assert not score_claims(answer, packet)["claims_correct"]


def test_missing_claims_not_scored():
    assert score_claims(None, b"unused")["claims_correct"] is None
    assert score_claims({"origin": "producer"}, b"unused")["claims_correct"] is None
