"""Audit paired candidate presentation and generate artifact-backed outcomes."""
import argparse
import copy
import hashlib
import json
from pathlib import Path


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--run", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    read = lambda n: json.loads((args.run / n).read_text())
    for n, h in read("status.json")["artifact_hashes"].items():
        assert hashlib.sha256((args.run / n).read_bytes()).hexdigest() == h
    assert hashlib.sha256((args.run / "predictions.json").read_bytes()).hexdigest() == read("prediction-freeze.json")["sha256"]
    calls, rows, scores = read("calls.json"), read("predictions.json"), read("scores.json")
    assert len(rows) == len(scores) == 4 and len(calls) <= 24
    for c in calls:
        assert hashlib.sha256(json.dumps(c["request"], sort_keys=True).encode()).hexdigest() == c["request_sha256"]
    checks = []
    for case in ("case-001", "case-002"):
        a = [c for c in calls if c["case"] == case and c["order"] == "source"]
        b = [c for c in calls if c["case"] == case and c["order"] == "reversed"]
        assert len(a) <= 6 and len(b) <= 6
        if not a or not b:
            checks.append({"case": case, "paired": False})
            continue
        first_a, first_b = a[0]["request"], b[0]["request"]
        assert len(first_a["messages"]) == len(first_b["messages"]) == 2
        altered = copy.deepcopy(first_b)
        content = json.loads(altered["messages"][1]["content"])
        entries = content["deployment_context"]["result"]["entries"]
        entries.reverse()
        altered["messages"][1]["content"] = json.dumps(content, sort_keys=True)
        assert altered == first_a
        if case == "case-002": assert first_a == first_b
        checks.append({"case": case, "paired": True, "only_entry_order_differs": True,
                       "entries": len(entries), "initial_requests_identical": first_a == first_b,
                       "raw_response_sequence_identical": [c.get("raw", {}).get("message") for c in a] == [c.get("raw", {}).get("message") for c in b]})
    lines = ["# Candidate-order development control", "", "Two cases, four paired jobs; not four independent incidents.", "",
             "| Case | Order | Status | Calls | Commit pass | Service hit | Duplicate citation count |", "|---|---|---|---:|---|---|---:|"]
    for r, s in zip(rows, scores):
        assert (r["case"], r["order"]) == (s["case"], s["order"])
        count = sum(c["case"] == r["case"] and c["order"] == r["order"] for c in calls)
        lines.append(f"| {r['case']} | {r['order']} | {r['status']} | {count} | {s['native_binary_pass']} | {s['service_correct']} | {r.get('duplicate_citation_count', 0)} |")
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "README.md").write_text("\n".join(lines) + "\n")
    (args.output / "pair-checks.json").write_text(json.dumps(checks, indent=2) + "\n")
    (args.output / "source.py").write_bytes(Path(__file__).read_bytes())
    print("\n".join(lines)); print(json.dumps(checks))


if __name__ == "__main__":
    main()
