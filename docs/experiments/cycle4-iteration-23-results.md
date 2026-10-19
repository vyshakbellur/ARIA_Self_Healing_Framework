# Cycle4 iteration23 — matched external baselines, contract corrected prospectively

## Outcome

Both ordinary and checklist agents match all canonical fields on cases011/012:
exact culprit commit, first failing service, downstream blast radius and action
category. Four reports represent **two incident clusters**, not four independent
incidents. No accuracy advantage for the checklist. All outputs remain frozen.

| Case | Arm | Calls / evidence calls | Estimated USD | API seconds | Final tools available |
|---|---|---:|---:|---:|---|
|011|ordinary|5 /10|0.072062|20.190|yes|
|011|checklist|5 /12|0.087236|19.609|no|
|012|ordinary|5 /12|0.080021|18.789|no|
|012|checklist|5 /12|0.080571|21.127|no|

Values transcribed from frozen delivery audits; not yet publication table generation.
Twenty requests cost$0.319890. Neither arm used excess-batch recovery. Three final
responses were context-budget forced; absence of further checks remains confounded.

## Question, design and falsification

Question: does a generic applicability/counterevidence checklist improve supported
attribution over ordinary diagnosis after fixing the shared reporting contract?
Alternative: both can already solve these cases, with residual explanation errors
not reflected in native scores. The latter is supported here.

Cases011/012 were selected in the iteration22 ledger before this batch. Exposure
scan examined30 prior trajectory/prediction files and83 budget request IDs, finding
no recorded model attempts for these IDs. They have developer/deterministic exposure;
this is not a pristine holdout. Initial spec, both prompts, schema, tool, sources,
catalogs and order were frozen before calls. Both arms froze before truth grading.
Order reversed for the second case. Same model, tools, recovery, budgets and shared
canonical field instructions; only a generic checklist differs. No oracle labels
were inserted into the prompt. No schema-enforced service taxonomy was inferred
from truth. The ordinary baseline receives the same contract improvements.

Artifacts: `experiments/runs/cycle4-iteration23-matched-v1`.
Full software regression:656 passed,1 skipped in23.81s;17 focused tests passed.
The testing-strategy skill guided legacy-default, request-ID isolation and prompt
equality checks. These counts do not measure diagnostic accuracy.

## Explanation review: case011

Both identify the writer change from BatchWriteItem to per-item PutItem, deployment,
observed capacity rise and throughput failures; both propose rollback. Checklist
explicitly notes that batching alone does not establish a change in write-unit
consumption, and notes alert/metric discrepancy (0.58 versus0.22 at17:23).

That reservation matters: [AWS's BatchWriteItem documentation](https://docs.aws.amazon.com/amazondynamodb/latest/APIReference/API_BatchWriteItem.html)
states that each put consumes the same write capacity whether processed in parallel
or not. Increased API call count does not alone explain increased consumed write
units. Workload, item size, retries or other behavior need evidence. The benchmark's
diff and temporal observations suggest a culprit, but do not independently execute
or establish the asserted mechanism. Do not treat a native pass as causal validation.

Both reports also describe the failing PutItem span as a child of the agent span.
The supplied child has literal trace_id `same`; the parent has a different concrete
trace ID. Interpreting this as a valid literal parent link is unsupported by the
recorded identities. Human-intended shorthand is plausible, but neither report
qualifies that assumption. This repeats the known benchmark shorthand pattern;
it is not a newly independent trace-failure mechanism or evidence of a new method.
Other logs support service impact without that trace claim.

## Explanation review: case012

Both match the limiter lock-removal diff to concurrent-map-write stacks and identify
frontend rather than cartservice as origin. Both distinguish later handler/flag
changes and propose reverting to a synchronized writer. Checklist explicitly uses
healthy checkout evidence and limits flag applicability to its observed route.
Ordinary states that not every5xx is proven to have the same cause. These are useful
qualifications; neither agent executes or validates rollback. Real deployment
ancestry/image provenance is not established by this snippet benchmark.

## Citation review and limits

All returned text exactly matches source bytes. Existing automated citation parser
does not parse bracket/`characters` forms here: zero parsed ranges is not a pass.
Manual interval comparison confirms cited ranges fall within delivered reads/search
matches. Ordinary011 uses approximate `~` endpoints, reducing citation precision.
Delivery is distinct from entailment: both011 trace claims remain unsupported even
though their cited trace file was read. No blanket faithful-explanation score.

## Decision and resource boundary

The shared contract appears usable on these two cases, but a before/after causal
improvement cannot be claimed because these differ from earlier cases. No ARIA
method advantage or human-time/repair result. Reserve remaining iterations for a
small broader matched external expansion, analysis and final critical synthesis,
not repeated tuning on011/012. Next cases013/014/015 are selected sequentially now,
before inspecting their outcomes; verify exposure and freeze all arms before calls.
Use the same contract and checklist unchanged. Treat this as baseline robustness,
not a new method. Stop expansion on resource bounds rather than substituting cases.

Cumulative estimated spend$1.624445; unresolved reserves$0.13; available$3.245555.
Cycle4 hosted attempts76. No VM or local inference used. Hard stop28 unchanged.
