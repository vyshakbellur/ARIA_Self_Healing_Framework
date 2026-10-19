# Cycle 2 iteration 11 completion

Created detached worktree `repos/otel-price-cycle2` at pinned b74a7bc revision; original
checkout remains clean. Added the declared three-line units>=100 conversion mutation
only to parseProductRow, plus Go invariant tests (zero, low-price control,99/100
boundary, high-price target, nanos/currency preservation and category parsing).
Fault is authored for the lab, not an allegation about upstream software.

Captured baseline source, mutated source, exact diff, tests and module lockfiles with
hashes at `experiments/runs/cycle2-iteration11-price-source-v1/`. Capture verified
that removing exactly the declared mutation yields byte-identical baseline source.
Original catalog seed confirms OLJCESPC7Z has USD101 units/960000000 nanos, making it
eligible for the prospective high-price fault without changing database contents.

14 existing provenance/container-contract tests passed; worktree diff whitespace
check passed. **Go tests have NOT run, no image has been built and no fault has been
deployed.** Host has no Go executable. Container build is the next gate; the source
mutation and test design are not counted as successful executable validation.
Available host disk was approximately102GiB; Ollama ps showed no loaded models.
No VM start or inference calls. Previous snapshots and results remain unchanged.

Next: resume isolated Colima without deleting profile/data, inspect available builder
images and mount scope, then run baseline/mutant/recovery Go tests via a captured
container build context. Source can be streamed as build context if the worktree is
outside permitted VM mounts; do not widen mounts unnecessarily. Record builder
digest and dependencies; fail the mutant invariant deliberately, retain its test log.
Only proceed to live service replacement after baseline and recovery pass and the
targeted mutant assertions fail as expected. Keep VM/inference sequential.
