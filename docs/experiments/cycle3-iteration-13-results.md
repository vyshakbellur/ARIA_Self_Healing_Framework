# Iteration13: logs join; metrics absent during capture

Captured window03:34:12.635468–03:34:18.314737UTC. Catalog logs192total:
180outside,12inside; no direct hostname attribute. Follow-up exact(traceId,spanId)
join resolves all12 to catalog traces,6per observed instance. Thus missing hostname
does NOT mean logs are unusable. Initial hostname-only audit preserved asv1;
v2adds exact span joins after inspecting log schema. This was exploratory audit
refinement, not a preregistered efficacy result. `covered_instances` in audit denotes
DIRECT hostname coverage; exact-span coverage is in its separate field.
Catalog metric points266total, alloutsidewindow. No contemporaneous catalog metrics
established. Do not use stale points or treat absence as healthy state.
Artifacts cycle3-iteration13-telemetry-audit-v1 and-v2.

Local source uses a periodic metric reader; short~5.7s window plausibly misses export,
but instrumentation/export failure is another explanation. Next discriminating
test: a fresh predeclared longer dwell, not retrospective time-window widening.
No model calls; VM shutdown confirmed. Current multimodal completeness gate fails
for metrics, not logs. No need to rebuild logging just to add duplicate identity.
