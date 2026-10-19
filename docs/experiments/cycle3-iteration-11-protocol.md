# Iteration11: simultaneous-build routing feasibility

Question: can two concurrent catalog builds produce distinguishable business
outcomes and trace-to-runtime associations while retaining the same service name?
Alternative failures: route ignores target, resource identity collapses instances,
startup/resources fail, or historical trace contamination creates false matches.
Use two loopback frontend paths with explicit catalog addresses and neutral slot
names; existing pinned images and dependencies only. This is controlled routing,
not a production load balancer or full mixed-version architecture reproduction.
Test overlay immutability/loopback binding and missing/ambiguous identity first.
Collect two products x two paths x three repeats=12requests, bracket runtime identity,
exact request trace IDs, independent known-price checks, and source-image records.
Accept only both paths' expected prices plus observed exact catalog hostname joins
and stable runtime; missing evidence fails, never inferred from slot name alone.
No model calls, no private upload, no database mutation. Stop only newly created
slot services in finally; preserve base services and artifacts. Stop VM afterward.
Old mutant has recorded working-tree source, not a new Git commit; do not assert
commit localization. Agent dataset design must remove evaluator slot-to-fault map
and phase labels and counterbalance routing before any efficacy comparison.
