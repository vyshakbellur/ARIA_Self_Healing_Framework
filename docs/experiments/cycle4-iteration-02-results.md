# Cycle4 iteration2: regression and shared-tool integration passed

Reconciled session47068: full suite569passed,1skipped in30.46s before integration.
Added an explicit cycle4 structured mode to the existing bounded pilot runner;
legacy mode and old frozen snapshots remain intact. Both prompt arms get the same
trace_identity schema/dispatcher and retain raw document retrieval. The tool cannot
read evaluator paths, execute shell or increase its output bound through arguments.
Structured evidence and query implementation are saved with each new run.

After integration28 selected cases pass: shared schema/dispatcher3, original paid
runner9, trace query6 and budget10. git diff --check passes. Unit checks are not an
end-to-end model success. No paid requests in this iteration.

Next test: one ordinary/checklist development pair on the same known capture.
Success requires actually retrieved trace-resource evidence and correct reported
instance scope, not merely correct commit. No retry or efficacy/novelty inference.
This is a tool-feasibility follow-up; after analysis stop reusing this easy case and
move to diverse case admission. New per-arm allocation$0.75, existing total$5 cap;
at most$1.50 allocated to this pair, retaining at least$3.064494 current headroom
for subsequent work even if both allocations are consumed.
