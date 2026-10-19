"""Transparent, non-oracle evidence acquisition for a development baseline."""
import copy


FUNCTIONAL_TASK = (
    "Investigate functional correctness of the recorded checkout requests across region/client cohorts: "
    "unexpected request failures or violated response/price contracts. Distinguish originating causes "
    "from services where failures appear. Healthy means no evidenced functional incident in these "
    "observed requests, not a guarantee about the whole system. Unknown is allowed for insufficient "
    "evidence. Single-request duration measurements do not establish a latency incident; performance "
    "diagnosis is outside this task. Use the supplied architecture, signals, deployed source and change "
    "records as evidence. A recent change is not necessarily causal. Do not propose processing orders "
    "with invented/default prices; maintain business correctness. Never execute remediation."
)


def functional_packet(packet):
    result = copy.deepcopy(packet)
    result["task"] = FUNCTIONAL_TASK
    return result


def deterministic_requests(packet, max_checks):
    """Rank observed errors; fetch signals, deployment, then affected/callee code.

    Uses only supplied E1/E3 and inventory, never evaluator labels, scenario names,
    latency noise, log fault words or the contents of a candidate commit diff.
    Ties are lexical and explicit. This is a baseline, not an optimal planner.
    """
    if not isinstance(max_checks, int) or isinstance(max_checks, bool) or max_checks < 0:
        raise ValueError("max_checks must be a nonnegative integer")
    inventory = packet["service_inventory"]
    if len(inventory) != len(set(inventory)) or not all(isinstance(s, str) for s in inventory):
        raise ValueError("invalid service inventory")
    evidence = {e["id"]: e for e in packet["evidence"]}
    counts = {service: 0 for service in inventory}
    for row in evidence.get("E3", {}).get("data", []):
        service, requests, errors = row["service"], row["requests"], row["errors"]
        if (service not in counts or type(requests) is not int or type(errors) is not int
                or not 0 <= errors <= requests):
            raise ValueError("invalid request/error observation")
        counts[service] += errors
    affected = sorted((s for s in counts if counts[s]), key=lambda s: (-counts[s], s))
    if not affected:
        return []
    declared = evidence.get("E1", {}).get("data", {}).get("services", {})
    callees = sorted({target for s in affected for target in declared.get(s, {}).get("calls", [])
                      if target in counts and target not in affected})
    requests = [{"tool": "inspect_signals", "service": s} for s in affected]
    requests += [{"tool": "inspect_deployment", "service": affected[0]}]
    requests += [{"tool": "inspect_service", "service": s} for s in affected + callees]
    return requests[:max_checks]
