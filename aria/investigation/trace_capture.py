"""Coverage barrier for known request traces, not a completeness claim for all traffic."""
import json
import math
import time


def complete_lines(raw):
    return raw[:raw.rfind(b"\n")+1]


def trace_services(raw):
    found = {}
    for line in complete_lines(raw).splitlines():
        for resource in json.loads(line).get("resourceSpans", []):
            service = next((a["value"].get("stringValue") for a in resource.get("resource", {}).get("attributes", [])
                            if a["key"] == "service.name"), "unknown")
            for scope in resource.get("scopeSpans", []):
                for span in scope.get("spans", []):
                    found.setdefault(span["traceId"], set()).add(service)
    return found


def wait_for_traces(read, ids, *, seconds=30, required=frozenset({"frontend", "product-catalog"}),
                    clock=time.monotonic, wall=time.time, sleep=time.sleep):
    ids = set(ids)
    if not ids or not required or not math.isfinite(seconds) or seconds <= 0:
        raise ValueError("nonempty coverage target and finite positive deadline required")
    start, wall_start = clock(), wall()
    attempts = []
    while True:
        raw = complete_lines(read())
        coverage = trace_services(raw)
        missing = sorted(i for i in ids if not required <= coverage.get(i, set()))
        elapsed = max(clock()-start, wall()-wall_start)
        attempts.append({"elapsed": elapsed, "missing_ids": missing, "bytes": len(raw)})
        if elapsed < 0:
            raise ValueError("clock moved backwards")
        if not missing and elapsed <= seconds:
            return raw, {"complete": True, "attempts": attempts}
        if elapsed >= seconds:
            return raw, {"complete": False, "attempts": attempts}
        sleep(min(1, seconds-elapsed))
