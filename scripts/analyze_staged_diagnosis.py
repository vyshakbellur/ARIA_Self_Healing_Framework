"""Post-freeze matched-raw-input and total inference-work audit."""
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def main():
    run = ROOT / "experiments/runs/cycle2-iteration22-staged-diagnosis-v1"
    raw = (run / "predictions.json").read_bytes()
    if sha256(raw).hexdigest() != json.loads((run / "freeze.json").read_text())["predictions_sha256"]:
        raise ValueError("prediction freeze mismatch")
    predictions = {r["arm"]: r["answer"] for r in json.loads(raw)}
    calls = json.loads((run / "calls.json").read_text())
    by_stage = {r["stage"]: r for r in calls}
    equality = None
    if "baseline" in by_stage and "staged" in by_stage:
        inputs = {s: json.loads(json.loads(by_stage[s]["wire_utf8"])["messages"][1]["content"]) for s in ("baseline", "staged")}
        claims = inputs["staged"].pop("intermediate_model_claims")
        equality = inputs["baseline"] == inputs["staged"]
        assert equality
        assert [c["unverified_model_output"] for c in claims] == [predictions[s] for s in ("database", "responses", "source")]
    totals = {}
    for arm, stages in (("baseline", ["baseline"]), ("staged", ["database", "responses", "source", "staged"])):
        attempted = [by_stage[s] for s in stages if s in by_stage]
        totals[arm] = {"assigned_calls": len(stages), "attempted_calls": len(attempted), "report_completed": arm in predictions,
            "completed_call_seconds": sum(c.get("timing", {}).get("wall_seconds", 0) for c in attempted),
            "input_tokens": sum(c.get("raw", {}).get("prompt_eval_count", 0) for c in attempted),
            "output_tokens": sum(c.get("raw", {}).get("eval_count", 0) for c in attempted)}
    report = dict(matched_raw_inputs=equality, unedited_intermediates=equality, work_excluding_shared_smoke=totals,
        reports={s: predictions.get(s) for s in ("baseline", "staged")},
        limitations="Single development incident; scripted evidence selection; unequal compute; manual semantic assessment separate")
    with (run / "analysis.json").open("x") as stream:
        json.dump(report, stream, indent=2)
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
