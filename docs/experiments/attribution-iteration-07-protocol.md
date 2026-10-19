# Iteration 7/25 — matched clean-audit control replication

Repeat iteration-6's eight synthetic interface jobs with the same frozen fixture
bytes, two model digests, options, ordering, prompts and schema. Only audit/input
reuse plumbing changes: deep-copied request objects and a SHA-256 of the exact
serialized HTTP body. Verify previous artifact hashes and fixture hashes before
reuse; never mutate original outputs. No prompt, enum or outcome tuning.

Maximum 16 local calls, 60 seconds per call, 12-minute start-call deadline; stop
batch on transport failure and retain every error/not-run job. No external
diagnosis calls this iteration. Compare observed outputs descriptively; repeated
deterministic controls are not statistical independent samples.

Gate: first request records have exactly the original system/user messages and
no hidden token; body hash matches saved request serialization; a correct request
precedes evidence delivery; second request contains the served token; decoded
answers match stage scoring; all frozen artifact hashes verify. Compare against
v1's intended initial two messages, explicitly a reconstruction of v1's mutated
record, not a claim that its audit was sound. Token-copy success is not RCA skill.

Add tests for fixture reuse and rejection of modified source data. Run full suite.
If audit gate passes, next iteration can begin the bounded adapted external pilot;
otherwise diagnose the specific remaining implementation failure.
