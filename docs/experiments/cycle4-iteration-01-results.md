# Cycle4 iteration1: structured trace identity retrieval

Question: was complete trace binding inaccessible or merely expensive to navigate?
Competing explanations: missing captured identity versus line-oriented retrieval
splitting trace IDs from resource context. Minimal test: observation-only structured
projection retaining raw-record pointers, exposed equally to all future comparators.
Acceptance: all captured matching spans recover without truncation under6000bytes;
missing/duplicate runtime identities remain unknown/ambiguous, not guessed.

Implemented `aria/investigation/trace_identity_query.py`; original artifacts unchanged.
18 selected unit cases passed (6 new query cases,10 library,2 observation).
Offline integration against cycle3 iteration20 capture:12 requests,6 spans each,
maximum4099byte response, no pagination required, all catalog runtime matches unique.
The evidence was present. A compact identity projection makes it retrievable in one
call, while full span attributes remain accessible through original observations.

This proves neither model use nor causal truth. Host matches are unsigned local
observations; timestamps are returned but validity across deployment intervals is
not enforced. Unknown traces return no matches, not a healthy/no-fault label.
Only the existing one-defect development capture was used; no independent cases added.
No API calls/spend. No novelty claim. Next gate: regression checks and equal-tool
agent integration, then a bounded pilot to see whether models actually complete joins.
