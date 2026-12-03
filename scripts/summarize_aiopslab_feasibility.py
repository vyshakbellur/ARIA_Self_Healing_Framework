"""Recompute the pilot summary from published captures; no model calls."""
import argparse
import gzip
import json
from pathlib import Path
from scripts.aiopslab_feasibility import recovery_verdict


def summarize(folder):
    def read(name):
        path = folder / name
        return gzip.decompress(path.read_bytes()).decode() if name.endswith(".gz") else path.read_text()
    healthy = json.loads(read("healthy-probe.json"))
    fault = json.loads(read("faulted-evaluation.json"))
    recovered = json.loads(read("recovered-evaluation.json"))
    delayed = json.loads(read("recovered-delayed-probe.json"))
    rows = [json.loads(line) for line in read("agent-01.jsonl.gz").splitlines()]
    verdict = recovery_verdict(healthy["functional_samples"], fault["functional_samples"],
                               recovered["functional_samples"], recovered["native_result"]["success"])
    actions = []
    cost = 0
    for row in rows:
        response = row["response"]
        text = "".join(c.get("text", "") for x in response["output"] for c in x.get("content", []))
        actions.append(json.loads(text))
        usage = response["usage"]
        cost += (usage["input_tokens"] * 5 + 1) // 2 + usage["output_tokens"] * 10
    return {"study": "one adapted development feasibility incident; no superiority claim",
            "upstream": healthy["upstream"], "applications": healthy["applications"],
            "verdict": verdict,
            "faulted_native_false_positive": fault["native_result"]["success"] is True and
                all(x["ok"] is False for x in fault["functional_samples"]),
            "delayed_functional_recovery": recovery_verdict(healthy["functional_samples"],
                fault["functional_samples"], delayed["functional_samples"], True)["functional_recovery"],
            "delayed_probe_seconds_after_initial_check": delayed["started_unix"] - recovered["finished_unix"],
            "agent_model": rows[0]["response"]["model"], "agent_turns": len(rows),
            "agent_submitted": rows[-1].get("termination") == "submitted",
            "agent_actions": actions,
            "summed_api_and_tool_seconds_not_mttr": sum(r["seconds"] for r in rows),
            "conservative_accounted_micro_usd": cost,
            "operator_repair_used": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    print(json.dumps(summarize(args.folder), indent=2))
