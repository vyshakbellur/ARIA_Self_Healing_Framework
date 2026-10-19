# Matched functional controls — development protocol, September 24

Freeze this plan before inference. Two real local HTTP fixture failures: pricing
renames amount to total, versus checkout filtering amount out before reading it.
Both affect every cohort, produce checkout KeyError amount / HTTP 500, and leave
pricing HTTP 200. Three requests per each of four cohorts in baseline, incident
and predefined recovery. Require total=1250 USD before and after the intervention.
Recovery and evaluator truth never enter diagnostic packets.

Raw artifacts are preserved. A tested functional projection removes durations,
timestamps and architecture capture revision and renames trace/span IDs while
preserving relationships. Require exact E1–E5 equality before calls. This isolates
functional observations, not raw performance. E6/E7 are unchanged; deployment
metadata and code are a combined treatment, not isolated code semantics.

Use existing deterministic/model-selected acquisition, unchanged functional task,
options, budgets and scoring. Run both gemma3:4b and gemma3:12b with passing
model-specific controls and identical source fixtures. Each model has two paired
cases; alternate policy order by case. At most 12 calls per model, 24 total.
Run sequentially, no retries, preserve failures. Stop on transport failure.
No VM, paid provider or remediation execution. Do not infer speed/size effects
from this tiny sequential run. Report origins and causal commits separately.

Also run the previously untested 4b acquisition comparison on the original four
development controls (at most 24 calls in a separate batch). This is not a rerun
of the completed 12b batch and not confirmatory model-size evidence. Keep healthy
false alarms, no-code blame and premature finalization in the results.

No efficacy, significance or publication-readiness claim follows from authored
cases. External adapter/provenance and a preregistered confirmation remain gates.
