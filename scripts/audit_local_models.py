"""Read-only local model configuration audit; no inference or model mutations."""
from datetime import datetime, timezone
import json
from pathlib import Path
from urllib.request import Request, urlopen

def main():
    out = Path(__file__).resolve().parents[1] / "experiments/runs/cycle2-iteration23-model-audit-v1"
    out.mkdir(exist_ok=False)
    with urlopen("http://localhost:11434/api/version", timeout=5) as response:
        version = json.load(response)
    records = []
    for model in ("gemma3:4b", "qwen3:8b"):
        with urlopen(Request("http://localhost:11434/api/show", data=json.dumps({"model":model}).encode(),
                            headers={"Content-Type":"application/json"}), timeout=10) as response:
            raw = json.load(response)
        row = {"model":model, **{key:raw.get(key) for key in ("template", "system", "parameters", "details", "capabilities", "model_info")}}
        records.append(row)
    audit = dict(at=datetime.now(timezone.utc).isoformat(), provider=version, models=records)
    (out / "audit.json").write_text(json.dumps(audit, indent=2) + "\n")
    print(json.dumps({"version":version,"models":[{k:r[k] for k in ("model","template","system","parameters","details","capabilities")} for r in records]},indent=2))

if __name__ == "__main__":
    main()
