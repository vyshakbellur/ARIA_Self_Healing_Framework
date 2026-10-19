"""All-case integration checks without reading evaluator labels."""
import argparse
import hashlib
import json
from pathlib import Path

from aria.investigation.external_evidence import ExternalEvidence


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifact", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    def save(name, obj):
        (args.output / name).write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n")
    save("status.json", {"status": "running", "model_calls": 0})
    (args.output / "source.py").write_bytes(Path(__file__).read_bytes())
    import aria.investigation.external_evidence as adapter
    (args.output / "adapter.py").write_bytes(Path(adapter.__file__).read_bytes())
    rows = []
    try:
        for i in range(1, 37):
            case = f"case-{i:03d}"
            session = ExternalEvidence(args.artifact, case)
            catalog = json.loads(session.request({"operation": "catalog"}))
            for f in catalog["files"]:
                response = json.loads(session.request({"operation": "read", "file": f["file"], "length": 32}))
                assert response["ok"] and response["sha256"] == f["sha256"]
            for name in ("../evaluator/ground_truth.json", "README.md", "../case-002/alert.json"):
                assert not json.loads(session.request({"operation": "read", "file": name}))["ok"]
            rows.append({"case": case, "catalog": catalog["files"], "calls": session.calls,
                         "response_bytes": session.bytes_returned, "audit": session.audit})
        save("coverage.json", rows)
        summary = {"cases": len(rows), "files": sum(len(r["catalog"]) for r in rows),
                   "optional_feed_cases": sum(any(f["file"] == "status_feed.json" for f in r["catalog"]) for r in rows),
                   "blocked_requests": 3 * len(rows), "model_calls": 0}
        save("summary.json", summary)
        hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in args.output.iterdir() if p.name != "status.json"}
        save("status.json", {"status": "completed", "artifact_hashes": hashes, "model_calls": 0})
        print(json.dumps(summary))
    except Exception as error:
        save("status.json", {"status": "failed", "error": f"{type(error).__name__}: {error}", "model_calls": 0})
        raise


if __name__ == "__main__":
    main()
