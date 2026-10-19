"""Fixture-specific claim scoring, never answer repair or generic causal proof."""
import json

CLAIM_FIELDS = {
    "observed_quantity": {"type": "integer"},
    "validator_accepted": {"type": "boolean"},
    "producer_matches_requested_quantity": {"type": "boolean"},
    "validator_decision_matches_positive_quantity_rule": {"type": "boolean"},
}


def score_claims(answer, packet):
    if answer is None or not all(key in answer for key in CLAIM_FIELDS):
        return {"claims_correct": None, "origin_self_consistent": None}
    evidence = json.loads(packet)["evidence"]
    observations = [row for row in evidence if row["source_uri"] == "snapshot:execution.json"]
    if len(observations) != 1:
        raise ValueError("exactly one fixture execution required")
    observation = json.loads(observations[0]["payload"])
    quantity = observation["producer_output"]["quantity"]
    accepted = observation["validator_accepted"]
    expected = dict(observed_quantity=quantity, validator_accepted=accepted,
        producer_matches_requested_quantity=quantity == 2,
        validator_decision_matches_positive_quantity_rule=accepted == (quantity > 0))
    truth = {key: type(answer[key]) is type(value) and answer[key] == value
             for key, value in expected.items()}
    producer = answer["producer_matches_requested_quantity"]
    validator = answer["validator_decision_matches_positive_quantity_rule"]
    implied = "producer" if producer is False and validator is True else (
        "validator" if producer is True and validator is False else "unknown")
    return {"claims_correct": all(truth.values()), "claim_scores": truth,
            "origin_self_consistent": answer.get("origin") == implied}
