# Cycle 2 iteration 4 protocol

Build a small executable development harness, not a production-system benchmark.
Run upstream producer and downstream validator code in a bounded Python subprocess;
capture real emitted observations and exact executed source hashes in snapshot v1.
Two arms: negative quantity from upstream with correct validator; valid quantity
with an inverted downstream predicate. Both should emit the same rejected response.
Oracle stays outside the model packet. Collector observes timestamps at capture;
do not claim these are historical production availability times.

Check baseline success, both failures, correct single-component repair, ineffective
wrong-component repair and unsafe bypass (error disappears but invariant fails).
No model inference, VM start or frozen artifact edits. Validate packets using the
previous boundary and run focused regressions. Exit is a verified mechanistic test
fixture, not evidence of ARIA diagnostic performance or cross-protocol generalization.
