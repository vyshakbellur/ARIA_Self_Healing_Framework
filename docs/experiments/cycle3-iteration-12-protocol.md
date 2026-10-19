# Iteration12: reversed routing and current-state evidence

Question: does the observed effect track the build rather than fixed request path,
and is contemporaneous data/config evidence available? Reverse baseline/mutant
assignment in a NEW run; do not alter previous results. Collect complete public-lab
catalog price rows before/after, feature-flag snapshot/stability, cumulative logs
and metrics plus capture-window timestamps. Existing trace/request joins remain.
Expected: wrong target prices move to slot-a; slot-b healthy; both controls healthy.
Reject if runtime/data/flag state changes or any price/identity check fails.
12requests, zero model calls. Before/after state is not continuous change auditing.
Cumulative logs/metrics require later time/identity filtering and coverage assessment;
file existence is not signal usefulness. Evaluator assignment remains separate,
and raw runner/build/check files must never become model-visible evidence.
Run existing focused tests, fresh capture, stop added services and VM. Passing is
collection/counterbalance feasibility for one mutation, not independent replication.
