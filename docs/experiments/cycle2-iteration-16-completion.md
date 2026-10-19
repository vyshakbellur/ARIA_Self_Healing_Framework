# Cycle 2 iteration 16 completion

Fresh prospective capture: `experiments/runs/cycle2-iteration16-price-barrier-v1`.
All18 price assertions passed: target101.96 ->10100.96 ->101.96, control21.95
throughout, all HTTP200. Database rows and actual catalog image IDs match the
predeclared phase expectations; flag bytes unchanged. Each phase captured all6
request IDs with both frontend and product-catalog spans:18/18 total. Barrier
waits were5.082s baseline,4.062s fault and4.070s recovery, below30s each.
Two readiness attempts per phase were preserved separately. Availability timestamps
and poll histories are in phases.json; analysis.json contains artifact hashes.

This prospectively validates the collection fix; iteration14's0/18 coverage is
unchanged. It does not establish completeness of all traffic or all signal types.
Three repeated requests per cohort and phase are not18 independent incidents.
One authored mechanism, no model inference, diagnosis efficacy or human-time result.

The testing-strategy skill guided failure-path checks: two mocked runner tests
confirm restoration is attempted after startup failure and restoration failure is
reported, not silently accepted.24 focused tests passed in0.04s. Broader mid-phase
failure injection remains additional coverage, not claimed tested here. Analyzer
now accepts an explicit input directory; historical default and artifacts preserved.
Runner status retains pending_analysis; separate immutable analysis.json is the
price-verification result rather than rewriting the capture status afterward.

Baseline image restoration verified; Colima VM confirmed stopped. No inference calls.
Next: construct a cutoff-aware diagnosis packet from the fault-time observations,
deployed source and architecture with controller/evaluator labels excluded. Do not
include recovery snapshots or final analysis/oracle. Test availability cutoffs,
source/image linkage and label isolation before a bounded matched-access pilot.
