"""Post-freeze diagnostic only: never edits or rescues scored predictions."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

from jsonschema import Draft202012Validator
from aria.investigation.external_pilot import schema_for_evidence, positive_evidence_ids


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--run", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    read = lambda n: json.loads((args.run / n).read_text())
    for name, h in read("status.json")["artifact_hashes"].items():
        assert hashlib.sha256((args.run / name).read_bytes()).hexdigest() == h
    calls = read("calls.json")
    for c in calls:
        delivered = []
        for m in c["request"]["messages"]:
            if m["role"] != "user": continue
            value = json.loads(m["content"])
            for key in ("evidence", "deployment_context"):
                e = value.get(key, {})
                if "id" in e and "result" in e: delivered.append(e)
        index = sum(x["case"] == c["case"] for x in calls[:calls.index(c)])
        assert c["request"]["format"] == schema_for_evidence(delivered, final_only=index == 5, contract="v2")
    rows = []
    for r in read("predictions.json"):
        final = [c for c in calls if c["case"] == r["case"]][-1]
        raw = json.loads(final["raw"]["message"]["content"])
        answer = raw["diagnosis"]
        branch = next(b for b in final["request"]["format"]["oneOf"] if
                      "diagnosis" in b["properties"] and
                      b["properties"]["diagnosis"]["properties"]["cause_kind"]["enum"] == [answer["cause_kind"]])
        errors = [{"validator": e.validator, "path": list(e.path), "message": e.message}
                  for e in Draft202012Validator(branch).iter_errors(raw)]
        relaxed = copy.deepcopy(branch)
        relaxed["properties"]["diagnosis"]["properties"]["evidence_ids"].pop("uniqueItems", None)
        rows.append({"case": r["case"], "errors": errors, "raw_citations": answer["evidence_ids"],
                     "all_ids_nonempty": set(answer["evidence_ids"]) <= set(positive_evidence_ids(r["delivered"])),
                     "raw_commit": answer["root_cause_commit"],
                     "would_pass_without_uniqueness": Draft202012Validator(relaxed).is_valid(raw),
                     "interpretation": "counterfactual schema diagnostic only; original rejected result retained"})
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "diagnostic.json").write_text(json.dumps(rows, indent=2) + "\n")
    (args.output / "source.py").write_bytes(Path(__file__).read_bytes())
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
