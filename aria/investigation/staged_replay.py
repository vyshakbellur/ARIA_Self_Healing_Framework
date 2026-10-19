"""Scripted selected-evidence staging, not autonomous retrieval."""
import json

def select(raw):
    packet = json.loads(raw)
    rows = packet["observations"]["evidence"]
    packet["observations"]["evidence"] = [r for r in rows if r["payload_kind"] != "otel.span"]
    packet["limitations"].append("All trace spans omitted in both diagnosis arms; scripted DB/API/source selection, not autonomous retrieval")
    return json.dumps(packet, separators=(",", ":")).encode()

def with_claims(raw, claims):
    if [r["arm"] for r in claims] != ["database", "responses", "source"]:
        raise ValueError("three ordered extraction records required")
    packet = json.loads(raw)
    links = {
        "database": [r["evidence_id"] for r in packet["observations"]["evidence"] if r["payload_kind"] == "database.rows"],
        "responses": [r["evidence_id"] for r in packet["observations"]["evidence"] if r["payload_kind"] == "http.response"],
        "source": [r["id"] for r in packet["resources"] if r["path"] == "src/product-catalog/main.go"]}
    packet["intermediate_model_claims"] = [{"stage":r["arm"], "parent_ids":links[r["arm"]],
        "unverified_model_output": r["answer"]} for r in claims]
    return json.dumps(packet, separators=(",", ":")).encode()
