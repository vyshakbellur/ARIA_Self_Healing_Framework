"""Verify frozen replay artifacts and report descriptive development checks only."""
import argparse
import hashlib
import json
from pathlib import Path

from aria.investigation.incident_packet import make_prompt, validate_answer


def verify_hashes(root, hashes):
    root = root.resolve()
    for name, expected in hashes.items():
        path = (root / name).resolve()
        if not path.is_relative_to(root):
            raise ValueError("artifact escapes root")
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"artifact changed: {name}")


def analyze(run):
    spec = json.loads((run / "spec.json").read_text())
    freeze = json.loads((run / "input-freeze.json").read_text())
    status = json.loads((run / "status.json").read_text())
    verify_hashes(run / "sources", spec["source_hashes"])
    verify_hashes(run, freeze["artifacts"])
    verify_hashes(run, {"results.json": status["results_sha256"]})
    if not status["model_digest_unchanged"]:
        raise ValueError("model digest changed")
    rows = json.loads((run / "results.json").read_text())
    expected = {(r["case_id"], r["treatment"]): r["prompt_sha256"] for r in freeze["prompt_hashes"]}
    if len(rows) != len(expected) or len({(r["case_id"], r["treatment"]) for r in rows}) != len(rows):
        raise ValueError("missing or duplicate terminal rows")
    output = []
    for row in rows:
        key = (row["case_id"], row["treatment"])
        directory = run / row["case_id"]
        packet = json.loads((directory / f"{row['treatment']}.packet.json").read_text())
        prompt = (directory / f"{row['treatment']}.prompt.txt").read_text()
        if make_prompt(packet) != prompt or hashlib.sha256(prompt.encode()).hexdigest() != expected[key]:
            raise ValueError("prompt/packet mismatch")
        if row["prompt_sha256"] != expected[key]:
            raise ValueError("result prompt mismatch")
        truth = json.loads((directory / "evaluator-only.json").read_text())
        if row["status"] == "valid":
            validate_answer(row["answer"], packet)
            if json.loads(row["raw_response"]["response"]) != row["answer"]:
                raise ValueError("answer/raw response mismatch")
            root_correct = row["answer"]["root_service"] == truth["root_service"]
            commit_correct = row["answer"]["suspected_commit"] == truth["causal_commit"]
            if (row["root_correct"], row["commit_correct"]) != (root_correct, commit_correct):
                raise ValueError("score mismatch")
        output.append({"case_id": key[0], "treatment": key[1], "scenario": truth["scenario"],
                       "status": row["status"], "root_correct": row["root_correct"],
                       "commit_correct": row["commit_correct"] if key[1] == "full_context" else None,
                       "elapsed_seconds": row["elapsed_seconds"],
                       "prompt_tokens": row.get("raw_response", {}).get("prompt_eval_count"),
                       "output_tokens": row.get("raw_response", {}).get("eval_count")})
    for case_id, *_ in spec["scenarios"]:
        directory = run / case_id
        low = json.loads((directory / "telemetry_inventory.packet.json").read_text())
        full = json.loads((directory / "full_context.packet.json").read_text())
        full_evidence = {e["id"]: e for e in full["evidence"]}
        if low["service_inventory"] != full["service_inventory"] or any(
            e != full_evidence[e["id"]] for e in low["evidence"]
        ):
            raise ValueError("unmatched evidence conditions")
    return {"artifact_integrity": "passed", "rows": output,
            "interpretation": "Authored development fixtures; no significance or generalization claim.",
            "mechanism_and_mitigation": "Require human review; reference validity is not correctness."}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", type=Path, required=True)
    args = parser.parse_args()
    result = analyze(args.run)
    with (args.run / "verified-analysis.json").open("x") as stream:
        json.dump(result, stream, indent=2)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
