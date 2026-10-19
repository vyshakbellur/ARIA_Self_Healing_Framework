# Iteration 2/25 — unchanged decoder replication on matched faults

Written before inference. Use the already frozen matched-control-collection-v1
case-06 and case-07, with E1–E5 functional equivalence and separate causal origins.
Apply exactly the v2 decoder from iteration 1 to both Gemma3:4b and Gemma3:12b,
both acquisition policies. Compare against their saved acquisition-matched v1 runs.
Do not change prompts, input packets, planner, budgets, options, truth or scoring.

Run 4B then 12B sequentially, alternating acquisition order across cases using
the existing runner. Each model has two deterministic calls and at most ten
model-selected calls: maximum 12 calls/model, 24 for this iteration. No retries.
Stop the iteration on a transport failure. Reject and retain malformed/truncated
responses. Use matching saved interface controls and before/after model digests.
The VM must stay stopped. No paid providers or remediation execution.

Preflight: v2 contract and reconstruction tests, frozen collection hashes,
projection equivalence, and prior-run reconstruction. Analyze each completed
batch and decoder-only comparison from immutable artifacts. Check initial
requests are identical except decoder format. Valid output, raw origin accuracy,
strict origin accuracy, exact causal commit and explanation/action quality are
distinct endpoints. Null is not a causal-commit hit. Tool requests are observed
behavior, not inferred from next-check text. No-code/healthy controls are absent
from this pair and must not be inferred; iteration 1 covers 4B controls only.

The original 12B four-control v2 evaluation is deferred to keep the worst-case
iteration call ceiling at 24. No significance or model-size generalization follows
from two authored cases. Regardless of outcome, prioritize the pinned external
grader/adapter audit next rather than further fixture prompt tuning.
