"""Fetch pinned text contracts, never execute upstream code or fetch oracle values."""
import argparse
import ast
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath
from urllib.request import Request, urlopen

COMMIT = "7e91ecdde0cb682673254dbaef2ed726f4808b18"
REPO = "edgedelta/root-cause-bench"
MAX_FILE = 1_000_000
HARNESS_FILES = frozenset({"configs/smoke-docker.yaml", "configs/leaderboard-v2-docker.yaml",
    "configs/all-models-docker.yaml", "scripts/rcabench_metrics.py", "scripts/run_baselines.py",
    "scripts/process_results.py", "conftest.py", ".github/workflows/oracle-check.yml"})


def selected(path):
    p = PurePosixPath(path)
    if p.is_absolute() or ".." in p.parts or "\\" in path:
        return False
    if path in ("README.md", "LICENSE", "pyproject.toml", "datasets/rootcausebench/README.md"):
        return True
    parts = p.parts
    return (len(parts) >= 4 and parts[:2] == ("datasets", "rootcausebench") and
            "/".join(parts[3:]) in ("tests/test_outputs.py", "tests/test.sh", "environment/Dockerfile",
                                   "instruction.md", "task.toml"))


def verify_blob(data, row):
    actual = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    if len(data) != row["size"] or actual != row["sha"]:
        raise ValueError("pinned blob integrity mismatch")


def get(url):
    req = Request(url, headers={"User-Agent": "ARIA-pinned-contract-audit"})
    with urlopen(req, timeout=30) as response:
        data = response.read(MAX_FILE + 1)
    if len(data) > MAX_FILE:
        raise ValueError("artifact exceeds byte budget")
    return data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--harness-only", action="store_true")
    args = parser.parse_args()
    out = args.output
    out.mkdir(parents=True, exist_ok=False)
    (out / "audit_source.py").write_bytes(Path(__file__).read_bytes())
    tree_bytes = get(f"https://api.github.com/repos/{REPO}/git/trees/{COMMIT}?recursive=1")
    tree = json.loads(tree_bytes)
    if tree.get("truncated") or tree.get("sha") != COMMIT:
        raise ValueError("incomplete or wrong tree")
    (out / "tree.json").write_bytes(tree_bytes)
    rows = [r for r in tree["tree"] if r["type"] == "blob" and
            (r["path"] in HARNESS_FILES if args.harness_only else selected(r["path"]))]
    if any(r["mode"] not in ("100644", "100755") or r["size"] > MAX_FILE for r in rows):
        raise ValueError("unsupported artifact mode/size")
    if sum(r["size"] for r in rows) > 10_000_000:
        raise ValueError("total acquisition budget exceeded")

    def fetch(row):
        data = get(f"https://raw.githubusercontent.com/{REPO}/{COMMIT}/{row['path']}")
        verify_blob(data, row)
        target = out / "upstream" / row["path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        record = {"path": row["path"], "git_blob": row["sha"], "size": len(data),
                  "sha256": hashlib.sha256(data).hexdigest()}
        if row["path"].endswith("tests/test_outputs.py"):
            parsed = ast.parse(data)
            record["ast_sha256"] = hashlib.sha256(ast.dump(parsed, include_attributes=False).encode()).hexdigest()
            record["functions"] = [n.name for n in parsed.body if isinstance(n, ast.FunctionDef)]
        return record

    with ThreadPoolExecutor(max_workers=4) as pool:
        files = sorted(pool.map(fetch, rows), key=lambda r: r["path"])
    paths = {r["path"] for r in tree["tree"]}
    cases = sorted({p.split("/")[2] for p in paths if p.startswith("datasets/rootcausebench/")
                    and p.endswith("/task.toml")})
    graders = [f for f in files if "ast_sha256" in f]
    groups = {}
    for f in graders:
        groups.setdefault(f["ast_sha256"], []).append(f["path"])
    report = {"commit": COMMIT, "scope": "static text-contract audit; no model inference or upstream execution",
              "harness_only": args.harness_only,
              "cases": cases, "case_count": len(cases), "files": files, "grader_ast_groups": groups,
              "tree_sha256": hashlib.sha256(tree_bytes).hexdigest(),
              "ground_truth_paths": sorted(p for p in paths if p.startswith("datasets/rootcausebench/")
                                           and "ground_truth" in p),
              "missing_graders": [c for c in cases if f"datasets/rootcausebench/{c}/tests/test_outputs.py" not in paths]}
    (out / "inventory.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    lines = ["# Pinned RootCauseBench contract inventory", "", f"Commit: `{COMMIT}`", "",
             f"Scenarios: {len(cases)}; acquired text files: {len(files)}; graders: {len(graders)}; distinct grader ASTs: {len(groups)}.",
             "", "No ground-truth contents, solutions, telemetry or model predictions acquired. No upstream code executed.",
             "", "| Grader AST SHA-256 | Cases | Representative |", "|---|---:|---|"]
    for digest, members in sorted(groups.items()):
        lines.append(f"| {digest} | {len(members)} | {members[0]} |")
    (out / "README.md").write_text("\n".join(lines) + "\n")
    (out / "status.json").write_text(json.dumps({"status": "acquired_verified", "model_calls": 0,
        "artifact_hashes": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in out.iterdir() if p.is_file()}}, indent=2) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
