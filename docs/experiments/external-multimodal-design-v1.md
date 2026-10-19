# External multimodal experiment: design, not execution freeze

2026-09-21. No external LLM calls or eligibility changes have been made. The
previous 1,422-case contract audit remains intact. This document records the
next implementation gates; unresolved items below prevent an honest freeze.

## Verified development evidence

`experiments/external/rcabench-fse/evidence-schema-development-v1/schema.json`
records hash-verified schemas for the already reserved development case
`ts5-ts-order-service-stress-svfvxk`. It has normal/abnormal gauges, sums,
histograms, logs and traces. Logs include timestamp, service, trace/span IDs,
level, message and template fields. Traces include timestamp, parent/span IDs,
service, duration, status and HTTP response status fields. No log content,
injection labels or conclusion values were copied into model inputs.

These are recorded benchmark observations, not generated Splunk-like examples.
Schema presence is not evidence of adequate temporal coverage, meaningful
failure logs, verified propagation, or availability across the whole population.
The discovery script did not repeat the completed population audit.

## Scientific target and constant evidence

Retain service inventory and the same incident evidence under all main
conditions. The main question is whether a supplied architectural map improves
diagnosis beyond available operational evidence, and whether missing or
incorrect maps change that benefit. Inventory removal is not a main operational
treatment. No claim of production deployment or autonomous remediation follows.

Proposed packet: time-binned metric trajectories, source-linked abnormal log
events, and trace error/latency evidence, with normal baselines. Include units,
missing intervals and truncation counts. No fabricated modality or unsupported
aggregation; cumulative sums and histograms need semantics established before
deriving rates or quantiles. Select evidence deterministically without fault
labels or model correctness, using a fixed budget established on development
cases. Keep all variants' telemetry packet hashes identical.

Trace evidence itself may reveal dependency relationships. If such evidence is
retained, graph ablation tests the incremental value of the supplied map, not
the absence of all relational information. Do not silently remove useful trace
fields to manufacture graph dependence. State this estimand before execution.

## Controls and moderators

- Graph controls: observed pre-fault map, no additional map, false-edge map,
  and incomplete map. Missing and false edges are different interventions.
  Hold service nodes fixed; report changed-edge and neighborhood fractions,
  connectedness and token budgets. Use predeclared multiple seeds where feasible.
  A fixed removal fraction is relative to the observed reference, not proof of
  complete real-world topology. Do not exclude awkward graphs after scoring.
- Development positive controls: small known graph tasks where constant local
  evidence is ambiguous but an explicit propagation rule makes relationships
  informative. Include repeated identical-prompt runs. These test the interface,
  not operational RCA, and never enter the external incident denominator.
- Ambiguity: define a label-free competing-service score/margin from the constant
  telemetry packet. Set normalization and any cutoffs using development data
  only; validate examples. Prefer a continuous interaction to many post-hoc bins.
- Propagation: use independently verified causal-path annotations if available.
  Injection origin plus temporal correlation or call reachability is not enough.
  The existence of `conclusion.parquet` is not proof of suitable annotations.
  Any evaluator-only annotation inspection must establish provenance and keep
  conclusions outside model inputs. If paths cannot be established, mark this
  moderator unavailable rather than rename a proxy as causal ground truth.
- Coverage: report natural missing instrumentation where independently measurable
  and controlled edge masking separately. Untraced metric services are unknown
  topology, not proven isolated services.

All moderator values must be computed independently of model outcomes and held
fixed across context treatments. Test a direct difference in treatment effects,
not significance in one group versus nonsignificance in another. Observational
propagation/ambiguity strata support effect heterogeneity, not proof that changing
the moderator causes the benefit. Masking supports a controlled information-loss
claim conditional on the observed graph.

## Freeze checklist and acceptance artifacts

1. Time-aware adapter fixtures: exact window/time-bin boundaries, absent intervals,
   source references, counter-reset handling where applicable, no fabricated
   quantiles, log/trace matching and token-budget accounting. Verify all new
   modality source hashes; preserve the earlier gauge-only adapter/results.
2. Label barrier: changing injection/conclusion labels cannot change the input
   packet, candidates, graph or ambiguity score. Scan chosen evidence for exporter
   fault-injection metadata leakage and document the outcome-blind policy.
3. Validate the positive control on development cases only; declare repeat count,
   acceptable interface behavior and handling of graphs with limited perturbability
   before the operational run. No endpoint-accuracy tuning on evaluation cases.
4. Resolve raw-deposit membership versus official split, development exposure and
   the 1,430/1,422 count discrepancy. If official correspondence remains unavailable,
   declare a distinct ARIA split with explicit provenance; do not call it official.
   Redistribution licensing is a release gate separate from scientific scoring.
5. Establish multi-root scoring, candidate coverage, applicable fault ontology,
   unconditional error denominators and case eligibility before predictions.
6. Select one runnable published LLM framework after checking its official artifact,
   modalities, supported backbone and budgets. A modified implementation needs
   adaptation disclosure; an ARIA prompt is not an independent framework baseline.
7. Freeze models, call/token budgets, repeat/shuffle seeds, complete factorial or
   explicitly limited design, incident-cluster hierarchy, main interaction and
   multiplicity families. Estimate precision and runtime before launching; repeated
   graph variants do not increase the number of independent incidents.
8. Export a hashed specification, exact case manifest and immutable input-packet
   hashes. Only then begin external model execution. All outcomes, including nulls
   and terminal failures, must be retained and reported.

The matched-summary/BARO diagnostics are informative about the previous compressed
metric setup. They cannot close these multimodal or propagation-validity gates.
