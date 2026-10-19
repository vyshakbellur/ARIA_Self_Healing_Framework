# Iteration17 — evidence delivery versus retrieval mechanism control

Two authored synthetic incidents share a coordinate-validation service, alert,
deployment ordering and a formatting decoy. In case001 a deployed threshold change
rejects valid latitude60; in case002 a behavior-preserving refactor correctly rejects
external latitude412.7. Both code and telemetry differ as a mechanism pair, not a
single-variable causal intervention. This is deliberately small, fully authored,
not blind, not production telemetry or external efficacy.

For each incident compare the existing indexed retrieval loop with an explicit
packet containing the complete small logs and commits files. Fixed packet policy:
read logs.ndjson then context/commits.json, first2048 characters each, no selection,
ranking, oracle access or filtering of candidate changes. Both fixtures must fit
fully; larger external data would need a separately frozen policy. All tools,
system text, v3 diagnosis semantics and Gemma3:4b settings remain fixed. Added
evidence IDs and schema citation choices necessarily differ with delivered evidence.
Initial alert/index retained; candidate decoy first in both cases/arms.

Jobs: case001 retrieval then packet; case002 packet then retrieval. Six calls/job,
24 total,900 output tokens/call,12000 message bytes,60sec call/720sec batch dualclock
guards. No retry. Freeze fixtures/sources/spec before inference; predictions before
scoring evaluator files. Report correct cause kind plus culprit, first service,
false code blame, full-log/full-commit acquisition and evidence-supported explanation
manual review separately. Citation validity is not entailment; remedies unvalidated.

Tests: confirm packet includes all candidates and complete logs without evaluator
fields; scripted loop verifies delivery and unchanged default behavior. A packet
gain supports acquisition as a bottleneck on these controls; failure even with
complete evidence identifies a remaining reasoning/contract problem. Neither
outcome justifies significance/generalization or continuing until success. After
this control select a bounded next intervention/replication step, stop at25 total.
