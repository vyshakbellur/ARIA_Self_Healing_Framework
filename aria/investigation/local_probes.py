"""Single-source diagnostic probes, not a general investigator or causal oracle."""
import json

ROW_SCHEMA = dict(type="object", properties={"rows": dict(type="array", items=dict(type="object",
    properties={"product_id": dict(type="string"), "units": dict(type="integer"), "nanos": dict(type="integer")},
    required=["product_id", "units", "nanos"], additionalProperties=False))}, required=["rows"], additionalProperties=False)
CODE_SCHEMA = dict(type="object", properties={k: dict(type="string") for k in
    ("programming_language", "mapping_function", "price_units_transformation")},
    required=["programming_language", "mapping_function", "price_units_transformation"], additionalProperties=False)

def jobs(raw):
    packet = json.loads(raw)
    evidence = packet["observations"]["evidence"]
    groups = [[r for r in evidence if r["payload_kind"] == kind] for kind in ("database.rows", "http.response")]
    source = [r for r in packet["resources"] if r["path"] == "src/product-catalog/main.go"]
    if len(groups[0]) != 1 or not groups[1] or len(source) != 1:
        raise ValueError("required source inventory mismatch")
    return [
        ("database", "Extract every supplied database row. Bind product_id to id, units to price_units and nanos to price_nanos using the supplied column names. Preserve integers exactly. Return rows only; do not infer API values.", json.dumps(groups[0]), ROW_SCHEMA),
        ("responses", "Extract one row per supplied HTTP response, preserving repeated responses. Bind product_id to body.id, units to body.priceUsd.units, nanos to body.priceUsd.nanos. Preserve integers exactly; do not substitute database values.", json.dumps(groups[1]), ROW_SCHEMA),
        ("source", "Read the whole supplied source file. State its programming language, the function mapping a database product row to a product object, and exactly how that function transforms price units. Include any conditional threshold and arithmetic operation; say absent if none. Do not diagnose services outside this file.", json.dumps(source), CODE_SCHEMA)]
