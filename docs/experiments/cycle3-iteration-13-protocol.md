# Iteration13: telemetry temporal/instance coverage audit

Question: are cumulative logs/metrics useful observations of the new mixed run,
or merely stale/background data? Audit event timestamps within recorded window
and catalog identity fields against runtime records. Zero inference/VM changes.
Report missing fields and unmatched records; never interpret absent logs/metrics
as application health. Do not broaden time window after seeing a desired result.
Acceptance for a modality: identifiable catalog records overlap the request window;
otherwise collection tuning/longer predeclared workload is needed. No claimed
metric anomaly or rate from counts alone; counters need temporal/denominator semantics.
