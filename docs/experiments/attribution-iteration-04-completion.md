# Iteration 4/25 — native external baselines reproduced

## Outcome

All six pinned RootCauseBench deterministic policies reproduced their upstream
reference totals across all 36 cases: 216 predictions, zero execution errors,
zero model calls. This is native policy/commit-scorer replication, **not** native
Harbor agent replication and not an ARIA efficacy result.

See the [artifact-generated table](../../experiments/external/rootcausebench-native-baselines-v1/README.md)
and [prospective protocol](attribution-iteration-04-protocol.md).
The policies obtain respectively 0, 8, 1, 6, 5 and 7 commit passes out of 36
(latest commit, always none, latest deploy, earliest deploy, alert-service deploy,
scripted RCA). Latest deploy blames an exact decoy in 30/36 cases; scripted RCA
does so in 27/36. Eight cases have no code cause. These are incident cases, not
healthy controls. Reference totals were checked after freezing local predictions.

## Verification and limitations

327 input files (291 visible, 36 evaluator truths) were independently rehashed
against both SHA-256 and pinned Git blob identifiers. All top-level artifact
hashes and the prediction freeze match. All 216 scores were independently
recomputed with the retained upstream function. Strict full-string equality
agrees with every native pass in this batch; prefix leniency does not change
these deterministic policy results. All failures remain in the denominator.

The runner passes only visible alert, commit and deployment objects to native
policy functions. It freezes predictions before parsing actual case oracle JSON.
Oracle files are stored separately under evaluator, but **this is an application
boundary, not an OS sandbox**. A future tool-using agent needs an enforced evidence
allowlist; unrestricted repository access would expose answers. Public developer
exposure remains disclosed; these are not blind holdout cases.

Nine synthetic controls execute the two unchanged native grader assertion
functions with temporary file paths, without invoking Harbor, installers or
test.sh. They confirm that an ambiguous culprit prefix passes, an abbreviated
decoy evades the exact decoy flag, null differs from literal none, and a
schema-invalid correct-commit answer can emit graded reward 1 while binary pass
fails. A wrong service/remediation can also receive graded 1 for the right commit.
These are grader semantics, not observed model exploitation. Native results are
preserved; no patched scorer is substituted. This is not a full verifier-runtime
integration test.

Two regression tests cover safe evidence-path classification and the native
grader controls. Full suite: **318 passed, 1 skipped in 24.81 seconds**. Testing,
code-review and documentation skills guided boundary checks and explicit limits
on the replication claim. Prior frozen experiment results were not rewritten.

## Interpretation and next iteration

Successful reference replication supports implementation fidelity of this small
external baseline layer. It neither establishes ARIA superiority nor resolves
the earlier model-selected acquisition and evidence-grounded reasoning failures.
The high decoy rates make recency-only attribution an important negative control,
not proof that an LLM will do better.

Next: freeze a bounded, read-only external retrieval contract (opaque case IDs,
all native modalities including optional status feeds, provenance and byte/token
limits, no evaluator/documentation navigation), and validate live tool-action
positive controls before launching external LLM diagnosis. Preserve native versus
adapted protocol distinctions and no-code versus uncertainty. No publication
readiness or autonomous-remediation claim is justified yet. Ledger: 4/25 complete.
