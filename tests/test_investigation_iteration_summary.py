import json

from scripts import summarize_investigation_iterations as report


def test_null_control_does_not_count_as_causal_commit_success(tmp_path, monkeypatch):
    rows = [
        {"case": "causal", "commit_correct": False,
         "result": {"status": "error", "diagnosis": None}},
        {"case": "innocent", "commit_correct": True,
         "result": {"status": "completed", "diagnosis": {"suspected_commit": None}}},
        {"case": "healthy", "commit_correct": False,
         "result": {"status": "error", "diagnosis": None}},
    ]
    values = {"results.json": rows, "evaluator-only.json": {
        "causal": {"causal_commit": "a" * 40},
        "innocent": {"causal_commit": None}, "healthy": {"causal_commit": None}},
        "calls.json": [{"raw": {"message": {"content": '{"request":{}}'}}}],
        "status.json": {"status": "completed"}}
    for name, value in values.items():
        (tmp_path / name).write_text(json.dumps(value))
    monkeypatch.setattr(report, "analyze", lambda _: {"root_correct": 0, "rows": [
        {"input_tokens": 10, "output_tokens": 2}]})
    result = report.summarize(tmp_path)
    assert result["causal_commit_hits"] == 0
    assert result["causal_commit_cases"] == 1
    assert result["noncausal_cases"] == 2
    assert result["noncausal_completed"] == 1
    assert result["completed_diagnoses"] == 1
    assert result["tool_requests"] == 1
