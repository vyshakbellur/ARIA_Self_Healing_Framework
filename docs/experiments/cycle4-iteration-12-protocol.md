# Iteration 12: hosted ordinary-agent external development controls

Selection frozen before new hosted inference: case-001 and case-002 from the pinned
RootCauseBench artifact, in that order. Previously developer/model-exposed controls,
NOT blind holdouts. No new case truth may be parsed until both first predictions
are frozen. Use existing native grader afterward and keep its output unchanged.

Question: does the hosted ordinary agent avoid the retrieval/attribution failures
seen in earlier small-model development runs? This is a fresh feasibility check,
not a controlled model-size comparison: tools and inference interfaces differ.
If both succeed, do not retrofit a policy to manufacture an advantage. If one fails,
classify missing evidence, retrieval, reasoning, output or grader failure before
deciding whether a matched checklist comparison would be informative.

Reuse ExternalEvidence unchanged: allowlisted public alert/logs/metrics/traces/
patterns and commit/deploy/flag context; no evaluator paths, repository shell or
hidden ground truth. Native Harbor/terminus-2 is not being reproduced. Do not call
snapshot reasoning a live microservice deployment or an executed repair test.

Hosted runner must preserve original ordinary-agent freedom with read/search,
explicit character offsets and continuation metadata. Show the alert and catalog,
not preselected culprit changes. At most10 model turns,3 tools/turn,30 tool calls,
131072 returned bytes and60000 serialized request bytes; no silent truncation.
Use gpt-6-sol low reasoning/default tier/2048 output tokens as in local baseline.
Record first responses, tool deliveries, all costs and incomplete outcomes.

Output: cause_kind(code/no_code/unknown), full root_cause_commit or null,
first_failing_service, blast_radius, remediation, explanation, evidence citations,
next_verification. Unknown is not equivalent to a positively diagnosed no-code
cause. Keep native score and separately report exact-full-SHA match, service,
blast radius, remediation, decoy attribution, output consistency and supported
citations. An answer containing the correct SHA is not necessarily a complete RCA.

Budget: at most$0.75 per case including unresolved reservations,350000microUSD
reserved per request, original persistent$5 ledger. Refuse calls leaving less than
$2 evaluation headroom. Recheck official price and current ledger before running.
No retries, no VM, no additional paid provider or private content.

Before spending, test API-tool argument routing into existing evidence interface,
invalid paths, budget exhaustion, incomplete outputs, no-code/unknown distinction,
native answer conversion and freeze-before-grade. Integration must preserve visible
source bytes and record its exact version. This protocol alone is not implementation
or a completed experiment. No population-level significance claim from two cases.
