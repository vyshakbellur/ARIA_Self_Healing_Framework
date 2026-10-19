# Iteration9 results

Phase-local audit: baseline/fault/recovery each6/6 known request traces with one
catalog resource identity per trace. All service.version=2.2.0, no service.instance.id
or container.id; hostnames differ per phase. Runtime identity records absent.
Artifact experiments/runs/cycle3-iteration9-identity-audit-v1/audit.json.
The cumulative files contain background/older spans, so all counts use exact phase
request IDs. This avoids misinterpreting historical resources as simultaneous rollout.
Conclusion: projection loss AND missing explicit runtime mapping; release version
alone cannot identify mutated source. No retroactive source attribution allowed.
Continue immediately with a new optional runtime-identity capture, tested separately.
Zero model calls. These18requests are not18independent incidents.
