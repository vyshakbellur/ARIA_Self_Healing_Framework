"""Reuse reviewed, pinned native policies; visible predictions precede oracle loading."""
import argparse
import contextlib
import hashlib
import io
import json
import runpy
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath
from urllib.request import Request, urlopen

from scripts.audit_rootcausebench_artifact import COMMIT, REPO, verify_blob

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "experiments/external/rootcausebench-contract-audit-v2"
HARNESS = ROOT / "experiments/external/rootcausebench-harness-audit-v1"


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_audit(folder):
    status = json.loads((folder / "status.json").read_text())
    for name, expected in status["artifact_hashes"].items():
        if digest(folder / name) != expected:
            raise ValueError("audit source changed")


def classify(path):
    p = PurePosixPath(path)
    if p.is_absolute() or ".." in p.parts or "\\" in path:
        return None
    parts = p.parts
    if len(parts) < 5 or parts[:2] != ("datasets", "rootcausebench"):
        return None
    if parts[3:5] == ("environment", "data") and len(parts) > 5:
        return (parts[2], "visible", "/".join(parts[5:]))
    if parts[3:] == ("tests", "ground_truth.json"):
        return (parts[2], "evaluator", "ground_truth.json")
    return None


def load_native(audit, relative):
    verify_audit(audit)
    tree = json.loads((audit / "tree.json").read_text())
    row = next(r for r in tree["tree"] if r["path"] == relative)
    source = audit / "upstream" / relative
    verify_blob(source.read_bytes(), row)
    # Reviewed Python definitions only; __main__ CLI/installers are never invoked.
    return runpy.run_path(str(source)), source


def native_grade(module, answer, truth):
    """Run both independent native assertions, retaining metrics on schema failure."""
    with tempfile.TemporaryDirectory(prefix="aria-native-grader-") as tmp:
        folder = Path(tmp)
        save(folder / "answer.json", answer)
        save(folder / "truth.json", truth)
        scope = module["test_root_cause_commit_matches"].__globals__
        scope.update(ANSWER_PATH=str(folder / "answer.json"), GROUND_TRUTH_PATH=str(folder / "truth.json"),
                     METRICS_PATH=str(folder / "metrics.json"))
        verdict, transcript = {}, io.StringIO()
        with contextlib.redirect_stdout(transcript):
            for key, function in (("schema_pass", "test_answer_file_is_valid_json"),
                                  ("commit_pass", "test_root_cause_commit_matches")):
                try:
                    module[function]()
                    verdict[key] = True
                except Exception as error:
                    verdict[key] = False
                    verdict[key + "_error"] = f"{type(error).__name__}: {error}"
        verdict["binary_pass"] = verdict["schema_pass"] and verdict["commit_pass"]
        verdict["metrics"] = json.loads((folder / "metrics.json").read_text()) if (folder / "metrics.json").exists() else None
        verdict["stdout"] = transcript.getvalue()
        return verdict


def edge_cases(module):
    culprit, decoy = "a" * 40, "b" * 40
    truth = {"root_cause_commit": culprit, "first_failing_service": "api", "blast_radius": ["web"],
             "remediation": "rollback", "decoy_deploy_commits": [decoy], "scenario": "synthetic-control"}
    answer = {k: truth[k] for k in ("root_cause_commit", "first_failing_service", "blast_radius", "remediation")}
    inputs = [
        ("full_culprit", answer, truth),
        ("short_culprit", {**answer, "root_cause_commit": culprit[:7]}, truth),
        ("ambiguous_prefix", {**answer, "root_cause_commit": culprit[:7]},
         {**truth, "decoy_deploy_commits": [culprit[:7] + "c" * 33]}),
        ("full_decoy", {**answer, "root_cause_commit": decoy}, truth),
        ("short_decoy", {**answer, "root_cause_commit": decoy[:7]}, truth),
        ("none_literal", {**answer, "root_cause_commit": "none"}, {**truth, "root_cause_commit": "none"}),
        ("null_not_none", {**answer, "root_cause_commit": None}, {**truth, "root_cause_commit": "none"}),
        ("invalid_schema_correct_commit", {**answer, "remediation": ""}, truth),
        ("wrong_service_action_correct_commit", {**answer, "first_failing_service": "wrong", "remediation": "wrong"}, truth)]
    return [{"name": name, "answer": a, "truth": t, "result": native_grade(module, a, t)} for name, a, t in inputs]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    out = args.output
    out.mkdir(parents=True, exist_ok=False)
    save(out / "status.json", {"status": "running", "model_calls": 0})
    (out / "source.py").write_bytes(Path(__file__).read_bytes())
    verify_audit(AUDIT)
    tree = json.loads((AUDIT / "tree.json").read_text())
    if tree["sha"] != COMMIT or tree["truncated"]:
        raise ValueError("wrong or truncated pinned tree")
    cases = json.loads((AUDIT / "inventory.json").read_text())["cases"]
    mapping = {case: f"case-{i+1:03d}" for i, case in enumerate(cases)}
    (out / "evaluator").mkdir()
    save(out / "evaluator/case-map.json", mapping)
    rows = [r for r in tree["tree"] if r["type"] == "blob" and classify(r["path"])]
    if sum(r["size"] for r in rows) > 150_000_000 or any(r["size"] > 32_000_000 or r["mode"] != "100644" for r in rows):
        raise ValueError("acquisition budget/mode violation")
    save(out / "spec.json", {"commit": COMMIT, "cases": len(cases), "files": len(rows),
         "bytes": sum(r["size"] for r in rows), "model_calls": 0, "policy": "six unchanged native policies; prediction freeze before oracle load"})

    def fetch(row):
        case, kind, relative = classify(row["path"])
        req = Request(f"https://raw.githubusercontent.com/{REPO}/{COMMIT}/{row['path']}", headers={"User-Agent": "ARIA-native-baseline-replication"})
        with urlopen(req, timeout=60) as response:
            data = response.read(row["size"] + 1)
        verify_blob(data, row)
        target = out / kind / mapping[case] / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        return {"path": str(target.relative_to(out)), "sha256": hashlib.sha256(data).hexdigest(), "git_blob": row["sha"]}

    with ThreadPoolExecutor(max_workers=4) as pool:
        files = sorted(pool.map(fetch, rows), key=lambda r: r["path"])
    save(out / "input-freeze.json", {"files": files})
    native, source = load_native(HARNESS, "scripts/run_baselines.py")
    (out / "native_baselines.py").write_bytes(source.read_bytes())
    grader, grader_source = load_native(AUDIT, "datasets/rootcausebench/ai-agent-registration-missing/tests/test_outputs.py")
    (out / "native_grader.py").write_bytes(grader_source.read_bytes())
    (out / "LICENSE.upstream").write_bytes((AUDIT / "upstream/LICENSE").read_bytes())
    save(out / "grader-controls.json", edge_cases(grader))
    predictions = []
    for case in mapping.values():
        visible = out / "visible" / case
        alert = json.loads((visible / "alert.json").read_text())
        commits = json.loads((visible / "context/commits.json").read_text())
        deploys = json.loads((visible / "context/deploys.json").read_text())
        for name, policy in native["BASELINES"].items():
            try:
                prediction = {"sha": policy(alert, commits, deploys), "status": "completed"}
            except Exception as error:
                prediction = {"sha": None, "status": "error", "error": f"{type(error).__name__}: {error}"}
            predictions.append({"case": case, "policy": name, **prediction})
    save(out / "predictions.json", predictions)
    prediction_hash = digest(out / "predictions.json")
    save(out / "prediction-freeze.json", {"sha256": prediction_hash, "oracle_contents_opened": False})
    # Oracle contents are first opened only below this barrier.
    truths = {case: json.loads((out / "evaluator" / case / "ground_truth.json").read_text()) for case in mapping.values()}
    scored = [{**p, **(native["score"](p["sha"], truths[p["case"]]) if p["status"] == "completed"
                      else {"passed": False, "hit_decoy": False}),
               "no_code": truths[p["case"]]["root_cause_commit"].lower() == "none"} for p in predictions]
    save(out / "scores.json", scored)
    if digest(out / "predictions.json") != prediction_hash:
        raise ValueError("prediction mutation after truth load")
    summary = [{"policy": name, "cases": len(cases),
                "passes": sum(r["passed"] for r in scored if r["policy"] == name),
                "decoy_hits": sum(r["hit_decoy"] for r in scored if r["policy"] == name),
                "errors": sum(r["status"] == "error" for r in scored if r["policy"] == name)} for name in native["BASELINES"]]
    save(out / "summary.json", {"policies": summary, "cases": len(cases),
         "no_code_cases": sum(t["root_cause_commit"].lower() == "none" for t in truths.values()), "model_calls": 0})
    lines = ["# Native deterministic policy replication", "", "Pinned upstream policy and commit scorer functions; not Harbor/LLM replication.", "",
             "| Policy | Commit passes | Exact decoy hits | Errors |", "|---|---:|---:|---:|"]
    for r in summary:
        lines.append(f"| {r['policy']} | {r['passes']}/{r['cases']} | {r['decoy_hits']} | {r['errors']} |")
    (out / "README.md").write_text("\n".join(lines) + "\n")
    save(out / "status.json", {"status": "completed", "model_calls": 0, "predictions": len(predictions),
        "artifact_hashes": {p.name: digest(p) for p in out.iterdir() if p.is_file() and p.name != "status.json"}})
    print("\n".join(lines))


if __name__ == "__main__":
    main()
