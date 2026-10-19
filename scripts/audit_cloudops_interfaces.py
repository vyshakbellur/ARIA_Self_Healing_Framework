"""Fetch only public interface code, never case metadata or ground truth."""
from hashlib import sha256
import json
from scripts.audit_cloudops import OUT, PIN, fetch

def main():
    out = OUT / "interfaces"
    out.mkdir(exist_ok=False)
    manifest = []
    for path in ("agents/cloudops_agent/tools/snapshot.py", "agents/cloudops_agent/tools/cloudops.py",
                 "agents/cloudops_agent/evaluation_utils/README.md", "agents/cloudops_agent/evaluation_utils/io.py",
                 "agents/cloudops_agent/run.py"):
        raw = fetch(f"https://raw.githubusercontent.com/LLM4Ops/Cloud-OpsBench/{PIN}/{path}")
        name = path.replace("/", "__")
        (out / name).write_bytes(raw)
        manifest.append(dict(path=path, local=name, sha256=sha256(raw).hexdigest(), bytes=len(raw)))
    (out / "manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print(json.dumps(manifest,indent=2))

if __name__ == "__main__":
    main()
