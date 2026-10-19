# Iteration 9/25 — acquisition-only deployment/commit join

Repeat the two development cases with the same installed 4B digest, diagnosis
schema, system prompt, model settings and six-call/12000-message-byte ceilings.
Change only initial acquisition: append a deterministic evidence packet joining
the alert service's deployments to exact full commit hashes in visible commits.
Include all matching deployments in original order, including innocent decoys;
no outcome labels, semantic ranking, temporal filtering or hand-picked code lines.
Retain full commit objects/diffs, explicit absent commits and source hashes.

This adds an initial host acquisition, not a matched consumed-evidence comparison.
Five model-selected requests remain available; both arms share inference/context
ceilings, not identical input lengths or tool consumption. The bundle consumes
one adapter operation and response-byte budget. If it exceeds 8000 serialized
bytes, return a marked overflow with no partial source pretending to be complete.
The pilot's two selected bundles were checked for visible-data shape/size only.

Maximum 12 calls, 60 seconds/call, 12-minute start-call deadline; halt on transport
failure. Keep v1 unchanged. Record input/settings/source hashes prospectively;
freeze both new predictions before loading case oracle content. Compare native
commit/service scores, reference validity, actual acquisition and manual support.
No contract fixes or result-dependent retries in this batch.

Unit tests: exact join, multiple same-service deployments/decoys preserved, missing
commits, duplicate hashes rejected, malformed inputs, bundle cap and accounting.
Full suite before handoff. Two exposed development cases do not establish efficacy,
statistical significance or novelty. No remediation execution.
