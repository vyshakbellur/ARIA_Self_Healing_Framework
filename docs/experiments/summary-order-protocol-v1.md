# Matched-summary and BARO order protocol v1

Declared 2026-09-21 before executing these new diagnostics. Post-confirmation
follow-up on the existing 400 RCAEval incidents, not a fresh confirmation or
public preregistration. Do not change the previous experiments or choose a
baseline after inspecting these results.

## Predictions

1. `summary_first`: extract only the exact saved telemetry-summary text from
   each incident's primary prompt; verify its recorded SHA-256. Predict the
   service of its first metric line. This uses the supplied ranking, not hidden
   raw-series precision. Equal displayed effects retain prompt order. Parse
   every line, require finite numbers and unique metric names, and fail closed
   on malformed input. No graph, candidate inventory or fault label is provided
   to this predictor. Report displayed top-effect ties, not presumed raw ties.
2. BARO factorial: all candidate metrics versus selected-20 metrics, crossed
   with original column order versus robust-effect-ranked order. Ranked-all
   appends any unscorable columns in their original order; none are silently
   removed. Within a selected set, only column order changes. Upstream BARO,
  preprocessing, candidate vocabulary and 600-second windows stay fixed.
   Independently reconstruct upstream max robust-scaled metric scores using its
   preprocessing, require agreement with its returned rank order, and report
   exact top-score ties across services. This audit cannot alter predictions.

Retain terminal algorithm/parse failures as incorrect, without retries. Service
AC@1 only: these methods do not predict fault classes. Ground truth is used only
by the evaluator. Archive all 400 summary predictions and 1,600 BARO predictions.

## Integrity and analysis

Verify saved primary/follow-up result hashes, prompt and summary hashes,
400-case membership and model-treatment cardinality. Recomputed telemetry must
match the archived summary. Reproduce both original BARO variants with identical
input hashes, statuses, service predictions and metric ranks before interpreting
new contrasts. A mismatch is an integrity blocker, not a newly improved score.

Compare each of the three existing models' four treatments against summary_first:
12 exploratory paired service contrasts, one Holm family. BARO has four planned
contrasts: ranked-minus-original at each metric set, and selected-minus-all at
each ordering. These form a separate four-test Holm family. Report the direct
selection-by-order difference-of-differences as one additional exploratory test,
not as a globally corrected confirmatory discovery.

Reuse the existing case-weighted cluster bootstrap/sign-flip implementation:
12 system/root-service clusters, 10,000 samples, seed29, with exact McNemar as
a paired sensitivity statistic. Report paired prediction changes even when
accuracy is unchanged, and per-system descriptive counts. No favorable subgroup
selection or prompt tuning. Strong heuristic performance does not prove the
LLMs use that heuristic or that edges never help.

## Acceptance tests

- Unit: exact summary extraction/hash rejection, malformed/nonfinite input,
  duplicate metrics, prompt-order ties, correct service extraction, four input
  variants with equal values and the required set/order relations.
- Integration: a tied-score upstream BARO fixture tests whether input order can
  change a top prediction. Use deterministic fabricated metric values only for
  this test, never as benchmark observations.
- Full run: 2,000 unique terminal case-method rows, both archived BARO variants
  reproduced on all400cases, exact evidence matches, no overwritten directories.
- Generated analysis/README with source snapshots, input/result hashes, explicit
  error counts, unconditional denominators and the above multiplicity families.

No external model calls are authorized by this script. External protocol work
must separately establish time-resolved evidence, graph controls, moderator
definitions, annotation availability, compatible published baseline and budget.
