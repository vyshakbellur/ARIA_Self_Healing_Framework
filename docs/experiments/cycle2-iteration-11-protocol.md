# Cycle 2 iteration 11 protocol

Prepare isolated pinned-source price mapping mutation and independent Go regression
tests. Maintain original checkout and baseline artifacts. Mutate only parseProductRow:
incorrectly convert units>=100 to cents in the units field, leaving nanos untouched.
Contract requires exact preservation of units/nanos/currency; controls below threshold,
threshold boundary and category parsing. Require baseline pass/mutant fail/revert pass
before claiming executable validation. Do not remove failing invariant test from build.

Host lacks Go. Prepare detached worktree and tests; inspect feasible container build
path without claiming build success. No inference, production actions, destructive
cleanup or modification of existing Compose. Record source hashes/diff and remaining
build/runtime gates. Fault is authored, not an upstream vulnerability/bug claim.
