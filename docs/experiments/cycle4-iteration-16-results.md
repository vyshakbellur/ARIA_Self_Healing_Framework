# Iteration 16: selective configuration fault reproduced and recovered

## Result

The live local experiment was admitted. A frontend currency endpoint changed from
`currency:7001` to `product-catalog:3550` caused EUR product requests to fail with
HTTP500 while USD requests stayed correct. Restoring the endpoint restored EUR
responses. A same-configuration frontend recreate before injection did not cause
the failure. This is one authored fault, not24 independent incidents or model wins.

| Phase | USD checks | EUR checks |
|---|---|---|
| Baseline | 3/3 HTTP200, USD101.96 | 3/3 HTTP200, EUR90.190181335 |
| Same-config restart | 3/3 unchanged | 3/3 unchanged |
| Wrong endpoint | 3/3 unchanged | 3/3 HTTP500 |
| Restored endpoint | 3/3 unchanged | 3/3 original EUR price |

Healthy EUR amounts agree within10nanounits with the demo's `101.96 / 1.1305`
conversion formula. This verifies an application business value, not just HTTP status.
Frontend error logs report `12 UNIMPLEMENTED: unknown service oteldemo.CurrencyService`.
The configuration fault originates at the frontend; the named CurrencyService in
the error is not proof that the currency container is broken.

## Evidence and competing explanations

All24 measured requests have phase-local frontend spans bound to the observed
frontend container ID and successful catalog GetProduct spans bound to its hostname.
Only fault-phase EUR requests have frontend error spans. The9 healthy EUR requests
have currency conversion spans; the3 failing EUR requests have none in the capture.
Absence alone is not proof of a failed route, but the endpoint observations, error
logs, selective control and reversal jointly support this injected mechanism.
Currency spans do not provide per-instance identity; do not invent that binding.

The frontend was recreated each phase; the restart-only control helps reject
restart alone as the explanation. Application image IDs remained unchanged.
Currency, catalog and database identities stayed stable; catalog prices and flags
were unchanged. All36 grouped admission predicates and all24 per-request business/
identity checks passed. These are dependent validation checks, not statistical
samples. No confidence interval or significance claim is justified from one fault.

Synthetic config history lives only in the new experiment-owned `config-history`
repository. The deployed config content was independently compared with `git show`
for each recorded commit. The candidate commit starts `84ff3d8`; the original starts
`d6de138`. This binds config history to a local runtime observation, not to an
authenticated deployment attestation. The application image's source revision is
still unknown; the inspected public source explains behavior but is not an exact
image-source proof.

## Implementation, tests and artifacts

- Capture: `scripts/cycle4_config_capture.py`; guarded allowlisted endpoints, no
  production access, no image builds/pulls requested, isolated config Git history,
  all commands retained, timestamped runtime observations and complete-line OTLP
  snapshots. Output directory is exclusive; original artifacts untouched.
- Independent admission: `scripts/audit_cycle4_config_capture.py`; separate price
  formula, status, timestamps, image/data/config and trace-identity checks.
- Artifact: `experiments/runs/cycle4-iteration16-config-journey-v1/`, including
  phases, original database, config commits, four telemetry snapshots, stdout/
  stderr frontend log streams, capture source, admission source and verdict.
- Tests:9 new focused capture/admission tests; full suite632passed1skipped in22.74s.
  New coverage rejects arbitrary endpoints, ambiguous env values, incorrect currency
  amounts, misleading HTTP200, transport loss substituted for HTTP failure and
  malformed response bodies. These are Python tests, not JUnit or agent diagnoses.

Capture and cleanup completed without reported errors; original endpoint and flags
restored. Benchmark VM stopped after capture. No API calls or costs this iteration.

## Scientific decision

Continue to an as-of evidence freeze and equal-evidence ordinary/checklist comparison.
The existing single-catalog observation builder is not directly suitable: this
capture has multiple runtimes, config history and a restart-control window. Preserve
those facts without giving the model phase labels, recovery results or admission
answers. Include observed error frequency as3/3 sampled EUR requests, NOT a production
error rate, and retain successful USD controls. Include actual logs and Git config
diff, not a hand-authored causal answer. Exclude post-fault recovery before inference.

This is likely an easy diagnosis for a strong coding agent. Do not hide its explicit
error message, rerun until a method wins, or call the extra failure class novelty.
If both baselines diagnose it correctly, the value is a reproducible operational
control. A policy advantage still needs a genuinely discriminating, independently
evaluated case. Restoring a known injected fault is experiment cleanup, not an
agent-selected repair or measured developer time saved. The testing-strategy and
documentation skills kept these distinctions explicit.
