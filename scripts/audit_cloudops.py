"""Metadata/interface audit only; never fetch benchmark cases or answer labels."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import Request, urlopen

PIN = "d79f1526a4c3315004c09457fbec588eb257dd1c"
OUT = Path(__file__).resolve().parents[1] / "experiments/runs/cycle2-iteration24-cloudops-audit-v1"

def fetch(url):
    with urlopen(Request(url, headers={"User-Agent":"ARIA-read-only-audit"}), timeout=20) as response:
        return response.read()

def main():
    OUT.mkdir(exist_ok=False)
    tree_raw = fetch(f"https://api.github.com/repos/LLM4Ops/Cloud-OpsBench/git/trees/{PIN}?recursive=1")
    (OUT / "tree.json").write_bytes(tree_raw)
    tree = json.loads(tree_raw)
    paths = [r["path"] for r in tree["tree"] if r["type"] == "blob"]
    manifest = {"at":datetime.now(timezone.utc).isoformat(), "commit":PIN, "tree_truncated":tree.get("truncated"),
        "tree_sha256":sha256(tree_raw).hexdigest(), "files":[]}
    for path in ("README.md", "LICENSE"):
        raw = fetch(f"https://raw.githubusercontent.com/LLM4Ops/Cloud-OpsBench/{PIN}/{path}")
        (OUT / path).write_bytes(raw)
        manifest["files"].append({"path":path,"sha256":sha256(raw).hexdigest(),"bytes":len(raw)})
    (OUT / "manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print(json.dumps({"manifest":manifest,"interfaces":[p for p in paths if p.startswith("agents/cloudops_agent/") and ("tool" in p.lower() or "eval" in p.lower() or p.endswith("run.py"))]},indent=2))

if __name__ == "__main__":
    main()
