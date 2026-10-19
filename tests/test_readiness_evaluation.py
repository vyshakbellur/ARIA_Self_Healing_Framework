import pytest
from scripts.evaluate_readiness import cluster_effect, paired, size_interaction


def test_cluster_estimate_is_case_weighted_not_cluster_weighted():
    r = cluster_effect({"a":1,"b":0,"c":0}, {"a":"x","b":"y","c":"y"}, iterations=100)
    assert r["difference_pp"] == pytest.approx(100/3)
    assert r["clusters"] == 2


def test_constant_size_effect_has_zero_interaction():
    faithful = {"a":True,"b":False}
    control = {"a":False,"b":True}
    r = size_interaction(faithful,control,faithful,control,{"a":"x","b":"y"})
    assert r["difference_pp"] == r["ci_low_pp"] == r["ci_high_pp"] == 0
    assert r["cluster_sign_flip_p"] == 1


def test_interaction_is_difference_of_effects_in_correct_direction():
    yes = {"a":True,"b":True}
    no = {"a":False,"b":False}
    r = size_interaction(yes,no,no,yes,{"a":"x","b":"y"})
    assert r["difference_pp"] == r["ci_low_pp"] == r["ci_high_pp"] == 200


def test_discordant_counts_and_paired_direction():
    r = paired({"a":True,"b":True},{"a":False,"b":True},{"a":"x","b":"y"})
    assert r["left_only"] == 1 and r["right_only"] == 0 and r["both_correct"] == 1
    assert r["difference_pp"] == 50


def test_interaction_rejects_missing_case():
    with pytest.raises(ValueError):
        size_interaction({"a":1},{"a":1},{"a":1},{},{"a":"x"})
