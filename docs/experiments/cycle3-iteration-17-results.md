# Iteration17: archived source matches; build recipe differs

Compared all6members per archived build context against pinned public Git revision
b74a7bc7bbe66099c61951f42b24dab8b6f02d18. Both generated protobuf files and go.mod/go.sum
match exactly. Baseline main.go matches; mutant main.go differs ONLY by declared
three-line units>=100 multiplication. Both Dockerfiles share the same custom
recorded recipe and differ from upstream Dockerfile. No hidden dependency/source
divergence observed among the6built files; this is not an audit of every runtime
base-image file or authentication of the build. Artifact cycle3-iteration17-source-audit-v1.

Decision: retain old results as working-tree/source-recorded experiments. To enable
real Git retrieval, create a separate public-source worktree with explicit synthetic
build-preparation and mutation commits, then rebuild from those Git objects and
capture a fresh deployment. Never assign a new commit retroactively to an old
deployment. This yields a reproducible authored analogue, not a historical defect
or new research contribution. No VM/model calls, original worktree unchanged.
