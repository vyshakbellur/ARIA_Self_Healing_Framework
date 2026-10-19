import hashlib

import pandas as pd
import pytest

from scripts.run_summary_order_diagnostics import baro_tie_audit, digest, factorial_frames, predict_summary, sha, summary_from_row, verify_metadata_hashes


def test_label_change_without_telemetry_change_fails_metadata_gate():
    original = b'{"root_cause_service":"a"}'
    changed = b'{"root_cause_service":"b"}'
    spec = {"manifest_file_sha256":sha(original), "split_file_sha256":"split-hash"}
    spec["spec_sha256"] = digest(spec)
    verify_metadata_hashes(spec, sha(original), "split-hash")
    with pytest.raises(ValueError, match="metadata changed"):
        verify_metadata_hashes(spec, sha(changed), "split-hash")
    with pytest.raises(ValueError, match="spec hash"):
        verify_metadata_hashes({**spec,"spec_sha256":"tamper"}, sha(original), "split-hash")


def line(metric, effect="2"):
    return f"{metric}: pre_median=1, post_median=3, delta=+2, robust_effect={effect}"


def test_first_metric_uses_prompt_order_even_when_displayed_effects_tie():
    result = predict_summary(line("z_service_cpu") + "\n" + line("a_service_cpu"))
    assert result["predicted_service"] == "z_service"
    assert result["displayed_top_effect_ties"] == 2


@pytest.mark.parametrize("summary", ["", "bad", line("cpu"), line("s_cpu", "nan"),
                                     line("s_cpu", "inf"), line("s_cpu", "-1"),
                                     line("s_cpu") + "\n" + line("s_cpu"),
                                     line("s_cpu", "1") + "\n" + line("t_cpu", "2")])
def test_malformed_summary_is_terminal_failure(summary):
    result = predict_summary(summary)
    assert result["status"] == "parse_error"
    assert result["predicted_service"] is None


def test_summary_hash_and_prompt_hash_verified():
    summary = line("s_cpu")
    prompt = "prefix\n## Telemetry evidence\n" + summary + "\n\n## Architecture context\nanything"
    row = {"prompt":prompt, "prompt_sha256":hashlib.sha256(prompt.encode()).hexdigest(),
           "telemetry_context_sha256":hashlib.sha256(summary.encode()).hexdigest()}
    assert summary_from_row(row) == summary
    with pytest.raises(ValueError, match="prompt hash"):
        summary_from_row({**row, "prompt":prompt+"tamper"})
    with pytest.raises(ValueError, match="summary hash"):
        summary_from_row({**row, "telemetry_context_sha256":"0"*64})


def test_factorial_preserves_values_sets_and_unscorable_columns():
    frame = pd.DataFrame({"time":[1,2], **{f"s{i}_cpu":[i,i+1] for i in range(25)}})
    ranked = [f"s{i}_cpu" for i in range(23,-1,-1)]
    variants = factorial_frames(frame, ranked)
    assert variants["all_original"].equals(frame)
    assert list(variants["all_ranked"].columns) == ["time",*ranked,"s24_cpu"]
    assert set(variants["selected_original"].columns) == set(variants["selected_ranked"].columns)
    assert list(variants["selected_ranked"].columns) == ["time",*ranked[:20]]
    assert list(variants["selected_original"].columns) == ["time",*[f"s{i}_cpu" for i in range(4,24)]]
    for variant in variants.values():
        pd.testing.assert_frame_equal(variant, frame[list(variant.columns)])


@pytest.mark.parametrize("ranked", [["missing_cpu"], ["s_cpu","s_cpu"]])
def test_invalid_rankings_fail(ranked):
    with pytest.raises(ValueError):
        factorial_frames(pd.DataFrame({"time":[1],"s_cpu":[1]}), ranked)


def test_upstream_baro_tied_scores_expose_order_behavior():
    pytest.importorskip("RCAEval", reason="optional benchmark extra not installed")
    from RCAEval.e2e.baro import baro
    frame = pd.DataFrame({"time":range(40), "a_cpu":[1,2]*10+[10,11]*10,
                          "b_cpu":[1,2]*10+[10,11]*10})
    forward = baro(frame.copy(), inject_time=20, dataset="ob", dk_select_useful=False)["ranks"]
    reverse = baro(frame[["time","b_cpu","a_cpu"]].copy(), inject_time=20, dataset="ob", dk_select_useful=False)["ranks"]
    assert set(forward) == set(reverse) == {"a_cpu","b_cpu"}
    assert forward[0] == "a_cpu" and reverse[0] == "b_cpu"
    audit = baro_tie_audit(frame, 20, "ob", baro, forward)
    assert audit["top_tied_services"] == ["a", "b"]
    with pytest.raises(ValueError, match="differs"):
        baro_tie_audit(frame, 20, "ob", baro, reverse)


def test_nonfinite_upstream_score_is_audited_not_repaired_or_dropped():
    pytest.importorskip("RCAEval", reason="optional benchmark extra not installed")
    from RCAEval.e2e.baro import baro
    frame = pd.DataFrame({"time":range(40), "a_cpu":[1,2]*10+[float("nan")]+[10,11]*9+[10],
                          "b_cpu":[1,2]*10+[10,11]*10})
    ranks = baro(frame.copy(), inject_time=20, dataset="ob", dk_select_useful=False)["ranks"]
    audit = baro_tie_audit(frame, 20, "ob", baro, ranks)
    assert {x["metric"] for x in audit["nonfinite_score_metrics"]} == {"a_cpu"}
    assert audit["top_score"] is None
    assert audit["top_score_kind"] == "nan"
    assert not audit["top_ties_identifiable"]
