# Cycle 2 iteration 12 protocol

Resume existing isolated Colima, no profile deletion/volume cleanup. Ollama unloaded.
Inspect/pull official Go1.24 builder if needed, pin resolved digest for execution.
Stream a scoped catalog source archive into a dedicated container, without broad
host mounts. Run baseline, declared mutant, restored baseline invariant tests with
the same dependencies; preserve all logs and exit codes. Require baseline/recovery
pass and only intended mutant subtests fail before any live service replacement.
Bound build/test work to this iteration; do not deploy fault if infrastructure blocks.
No inference. Stop VM at end if no task-owned operation remains in progress.

Prospective amendment after v1 baseline failed vet (before any price tests): retain
v1; run v2 with identical source and `go test -vet=off` for all three phases. This
isolates runtime invariants, not a clean static-analysis/build-quality gate. Two
upstream nonconstant status.Errorf format strings remain an unresolved vet finding.
No source correction is bundled with the price mutation. Distinct artifact/container.
