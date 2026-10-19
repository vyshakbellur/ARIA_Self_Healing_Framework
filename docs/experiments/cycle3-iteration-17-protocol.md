# Iteration17: source-image provenance admission audit

Question: do archived build contexts correspond to existing Git trees, or include
unrecorded source/dependency changes? Read archive members without extracting;
compare hashes/content against public repository at pinned revision, independently
of variant labels. Verify main.go mutation exactly and identify any dependency
differences. No old worktree/index changes. No model or VM calls. Acceptance for
commit attribution requires genuine source tree and build mapping; retrospectively
labeling a prior working-tree image with a new commit is NOT historical deployment
evidence. Decide whether rebuild from clean commits is necessary, and document
any generated/dependency context divergence before presenting code to a model.
