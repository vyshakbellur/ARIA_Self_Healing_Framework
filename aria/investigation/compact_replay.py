"""Reversible evidence metadata factoring; no semantic selection or source deletion."""
import copy
import json

def compact(raw):
    obj = json.loads(raw)
    rows = obj["observations"].pop("evidence")
    shared = {k: v for k, v in rows[0].items() if k != "payload" and all(r.get(k) == v and k in r for r in rows)} if rows else {}
    records = []
    for row in rows:
        record = {k: v for k, v in row.items() if k not in shared}
        try:
            record["payload"] = json.loads(record["payload"])
            record["payload_json_encoded"] = True
        except (ValueError, TypeError):
            record["payload_json_encoded"] = False
        records.append(record)
    obj["observations"]["evidence_encoding"] = {"description": "Each evidence record inherits all shared fields; payload objects are decoded original JSON, not summaries",
        "shared": shared, "records": records}
    return json.dumps(obj, separators=(",", ":")).encode()

def expand(raw):
    obj = json.loads(raw)
    encoding = obj["observations"].pop("evidence_encoding")
    rows = []
    for record in encoding["records"]:
        row = {**copy.deepcopy(encoding["shared"]), **record}
        if row.pop("payload_json_encoded"):
            row["payload"] = json.dumps(row["payload"], sort_keys=True, separators=(",", ":"))
        rows.append(row)
    obj["observations"]["evidence"] = rows
    return obj
