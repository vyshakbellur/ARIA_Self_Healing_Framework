# Iteration21: equal-access retrieval gate

Question: can a bounded read-only tool expose the fresh observations and actual
catalog source/Git history without exposing evaluator assignments or pass labels?
Unit tests cover lossless pages, size limits, literal search, invalid IDs/cursors,
and fail-closed oversized records. Integration gate reconstructs every document,
checks committed source hashes against the build records, and reviews document names.
No paid inference in this iteration. Same library will be available to all pilot arms.

Scope limitation: catalog build inputs and immediate commit diffs only; not a
general cross-repository agent. Original synthetic commit messages are retained.
This is a transparent easy feasibility case, not a blinded publication benchmark.
