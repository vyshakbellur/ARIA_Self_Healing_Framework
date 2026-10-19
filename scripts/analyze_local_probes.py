"""Score exact captured-value bindings only after the prediction freeze."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def main():
    run = ROOT / "experiments/runs/cycle2-iteration21-local-probes-v1"
    raw = (run / "predictions.json").read_bytes()
    if sha256(raw).hexdigest() != json.loads((run / "freeze.json").read_text())["predictions_sha256"]:
        raise ValueError("prediction freeze mismatch")
    predictions = {r["arm"]: r["answer"] for r in json.loads(raw)}
    packet = json.loads((run / "packet.json").read_text())
    expected = {"database": [], "responses": []}
    for row in packet["observations"]["evidence"]:
        value = json.loads(row["payload"])
        if row["payload_kind"] == "database.rows":
            for line in value["rows"].splitlines():
                product, currency, units, nanos = line.split("|")
                expected["database"].append((product, int(units), int(nanos)))
        if row["payload_kind"] == "http.response":
            body = json.loads(value["body"])
            expected["responses"].append((body["id"], body["priceUsd"]["units"], body["priceUsd"]["nanos"]))
    scores = {}
    for stage, truth in expected.items():
        answer = predictions.get(stage)
        actual = [(r["product_id"], r["units"], r["nanos"]) for r in answer["rows"]] if answer else []
        scores[stage] = {"complete": answer is not None, "exact_multiset_match": Counter(actual) == Counter(truth),
            "matched_rows": sum((Counter(actual) & Counter(truth)).values()), "expected_rows": len(truth)}
    report = {"value_bindings": scores, "source_answer_for_manual_review": predictions.get("source"),
        "scope": "localized comprehension, not end-to-end diagnosis"}
    with (run / "analysis.json").open("x") as stream:
        json.dump(report, stream, indent=2)
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
