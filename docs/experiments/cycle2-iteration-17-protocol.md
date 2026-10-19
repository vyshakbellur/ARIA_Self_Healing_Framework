# Iteration17 protocol

Offline packet boundary implementation. No inference. Build an allowlisted
projection of fault-phase requests, database rows, deployed image and matching
native trace spans, using the recorded phase availability time as a conservative
upper bound for observations captured before it. Exclude phase/cohort injection
labels, readiness, recovery, controller commands, analysis and evaluator metadata.
Retain native response bodies and selected native span semantics; mark partial.
Validate source hash against the unique successful image build separately. Do not
invent historical source/architecture retrieval availability. If not recorded,
defer full-context packet and describe this output as an observation-only replay.
Test future cutoffs, unrelated traces, oracle mutations and source/image mismatch.
Use a new immutable artifact directory and preserve every earlier result.
