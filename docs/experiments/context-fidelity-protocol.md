# ARIA Context-Fidelity Experimental Protocol

**Protocol version:** 0.2-draft
**Dataset freeze:** RCAEval revision `afeacb11bcc94dadfd1c8f483ee4377b2b8b614e`
**Status:** Frozen two-model, 400-case confirmation and preregistered analysis complete

## Research question

Does faithful dependency-edge information improve LLM root-cause localization
over the information already present in telemetry and service labels, and does
performance degrade under plausible but incorrect edges?

This is an evaluation contribution. It does not claim a new generic RCA agent,
new benchmark, or validated remediation system.

## Frozen population and separation of roles

The official `cases.parquet` index contains 735 cases: RE1=375, RE2=270, and
RE3=90. ARIA uses official RCAEval 1.6.0 readers for both legacy and Parquet
layouts and anchors every window on the canonical injection timestamp.

Two cases are excluded
before model execution because the pinned official injection timestamp falls
outside the available metric interval:

- `re1ob_currencyservice_loss_1`
- `re1ob_productcatalogservice_cpu_3`

Exact evidence and reasons are recorded in
`experiments/config/rcaeval_afeacb11_release.json`. Exclusions may not be added
after outcomes are inspected; a new exclusion requires a new selection hash and
sensitivity analysis including the affected terminal rows as incorrect.

The primary claim is restricted to the two systems with trace-observable
dependencies: Online Boutique and Train Ticket. The 60 RE2 repetition-1 OB/TT
cases are used only to calibrate service vocabularies and pre-fault topology and
are never evaluated. After the two upstream-invalid cases are removed, the
evaluation population is 428 cases:

| Suite | Online Boutique | Train Ticket | Total |
|---|---:|---:|---:|
| RE1 | 123 | 125 | 248 |
| RE2 repetitions 2–3 | 60 | 60 | 120 |
| RE3 | 30 | 30 | 60 |
| **Total** | **213** | **215** | **428** |

A deterministic, coverage-seeking 28-case development pilot is removed from
the inferential population. The untouched confirmatory population is therefore
exactly 400 cases, exceeding the original 375-case experiment. Pilot and
confirmatory outcomes may not be pooled. The frozen IDs and hashes are stored in
`experiments/artifacts/context_fidelity_split_v1.json`.

Sock Shop is not silently assigned a hand-written graph. It is deferred to a
separate source-derived robustness study and cannot be pooled with the primary
claim.

## Treatments

The primary confirmatory comparison uses four conditions:

1. telemetry only;
2. service labels only;
3. faithful directed topology;
4. directed-degree-preserving shuffled topology.

Reversed topology and one-hop topology are secondary mechanistic conditions and
are not part of the first confirmatory run.
Shuffling preserves the node set, edge count, per-node in-degree, per-node
out-degree, self-loop prohibition, duplicate-edge prohibition, and weak
component membership. Seeds are fixed before execution.

Treatment names are stored in artifacts but never shown in prompts. Treatment
order is deterministically randomized by case and recorded to prevent temporal
load or thermal effects from aligning with one condition.

## Telemetry policy

- Use a 600-second metric window immediately before injection and a 600-second window
  beginning at injection.
- Never impute a missing modality or metric series.
- Rank metric changes by absolute robust effect using the pre-window median and
  median absolute deviation.
- Use the same top 20 metric lines in every treatment for a case.
- Filter metric columns through the service vocabulary frozen from the held-out
  calibration cases; evaluation files cannot introduce candidates.
- Preserve the raw metric name, pre/post medians, signed delta, and robust
  effect in the prompt.

Twenty metrics is a resource decision established before the pilot. A real
single-case throughput check reduced Qwen3 8B input from 2,379 to about 1,217
tokens and wall time from 26.5 seconds to approximately 6-13 seconds after
model loading. Any alternative metric budget is a separately hashed experiment.

## Models and generation

Initial models already available locally:

| Model | Frozen Ollama model manifest digest |
|---|---|
| Qwen3 8B | `sha256:500a1f067a9f782620b40bee6f7b0c89e17ae61f686b92c24933e4ca4b2b8b41` |
| Gemma 3 4B | `sha256:a2af6cc3eb7fa8be8504abaf9b04e88f17a119ec3f04a3addf55f92841195f5a` |
| Gemma 3 12B | `sha256:f4031aab637d1ffa37b42570452ae0e4fad0314754d17ded67322e4b95836f8a` |

Every request records model name and digest, temperature, seed, top-p, top-k,
context window, maximum output tokens, prompt token count, output token count,
wall latency, model duration, load duration, runtime version, explicit thinking
mode, and completion reason. JSON mode is mandatory. Output-limit termination
is a terminal failure even when the prefix parses as valid JSON.

The 4B/12B Gemma pair is the within-family size comparison. Qwen3 8B is a
cross-family robustness check. The 12B full run is permitted only after the
pilot passes because its measured single-case latency is about 40 seconds.

## Prediction and failures

The required output is one strict JSON object. Service predictions use exact
canonical graph labels. A response such as `adservice_cpu` may be adapted to
`adservice` only when the suffix is a recognized RCAEval metric indicator and
the service prefix matches exactly; both the raw value and adapter name are
persisted. Arbitrary substring or fuzzy matching is prohibited.

Every selected case-treatment pair produces one terminal row:

- `success`;
- `parse_error`;
- `schema_error`;
- `inference_error`.

All non-success rows count as incorrect. No retries are allowed in the primary
analysis; retry behavior, if studied, is a separate intervention.

## Outcomes and statistical analysis

Primary outcome: service localization AC@1 over the frozen unconditional
denominator. Secondary outcomes: fault-type accuracy and joint service/fault
accuracy.

Faithful topology is compared pairwise with labels-only and shuffled topology.
Report both-correct, faithful-only, comparator-only, and neither-correct counts;
the case-weighted accuracy difference in percentage points; a cluster-aware
sign-flip p-value; exact McNemar as a descriptive sensitivity statistic; and a
10,000-iteration cluster bootstrap confidence interval. Clusters are root-cause
service within system. Apply Holm correction only across faithful-vs-labels and
faithful-vs-shuffled. Report all secondary and subgroup analyses as exploratory
unless declared before the pilot.

### Operational definitions

- **Service AC@1 (accuracy at one):** the fraction of all selected cases for
  which the model's single top-ranked canonical service exactly equals the
  canonical root-cause service. The denominator is unconditional: parse,
  schema, inference, and output-limit failures remain in the denominator and
  count as incorrect. Fault-type accuracy and joint service/fault accuracy are
  reported separately; they must not be combined with logical OR.
- **Exact McNemar test:** a paired test computed only from discordant cases. If
  `b` cases are correct only under faithful topology and `c` only under the
  comparator, it tests the null that `b` and `c` are equally likely. It is a
  descriptive sensitivity analysis here because repeated injections are
  clustered within root-cause service and system; it is not the primary
  inferential test and is not an effect size.
- **95% cluster-bootstrap confidence interval:** a percentile interval for the
  faithful-minus-comparator AC@1 difference, obtained by resampling frozen
  root-cause-service-within-system clusters 10,000 times. It quantifies sampling
  uncertainty under this clustering scheme. An interval spanning zero is
  inconclusive; it does not prove equivalence. A confidence interval is not the
  probability that the fixed, observed interval contains the true effect.
- **Canonical RCAEval case:** a row read from the official RCAEval 1.6.0
  `cases.parquet` at dataset revision
  `afeacb11bcc94dadfd1c8f483ee4377b2b8b614e`, using its indexed injection time,
  system, fault type, root-cause component, and repetition. Directory-name
  inference and locally invented labels are prohibited.
- **RE2 repetition:** RE2 contains independently executed repeated injections
  of the same system/service/fault configuration. Repetition 1 is a calibration
  execution, not a duplicated evaluation row; repetitions 2 and 3 form part of
  the evaluation population. No telemetry from an evaluation repetition may
  contribute to topology or vocabulary calibration.
- **Faithful topology:** the frozen directed caller-to-callee graph observed in
  trace spans from 300 to 30 seconds before injection in held-out RE2
  repetition-1 cases. Its candidate-node vocabulary is frozen from those same
  calibration cases and includes trace-unobserved isolates. It contains no
  evaluation outcome or ground-truth edge annotation.
- **Component-preserving shuffled topology:** a negative-control graph generated
  by directed edge swaps that preserve the exact node set, edge count, every
  node's in-degree and out-degree, weak-component membership, and the absence of
  self-loops and duplicate edges, while changing caller/callee identities when
  feasible. It tests whether the semantic correctness of edges matters beyond
  labels, graph size, degree structure, connectedness, and approximate prompt
  budget.

Statistical significance is assessed only under the preregistered comparisons
and family-wise threshold: Holm-adjusted `p < 0.05`. Statistical significance
does not establish practical importance. Raw discordant counts, effect sizes,
confidence intervals, and all adjusted and unadjusted p-values are reported.

## Execution gates

1. **Completed:** 735-case canonical index contract.
2. **Completed:** official JSON/Parquet reader equivalence on a real case.
3. **Completed:** exhaustive telemetry contracts for all 360 RE2/RE3 cases.
4. **Completed with exclusions:** exhaustive RE1 contracts, 373/375 valid.
5. **Completed:** real Qwen JSON-mode smoke test with terminal artifact.
6. **Completed for the primary claim:** freeze held-out, trace-derived OB and TT
   topologies and confirm every root-cause service exists in its candidate graph.
7. **Completed:** freeze 28 pilot and 400 disjoint confirmatory IDs.
8. **Completed:** freeze content-addressed experiment specs for both pilot models.
9. **Completed:** run the 28-case pilot; both models produced 112/112 successful rows.
10. **Completed:** execute the untouched 400-case confirmatory run; both models
    produced 400 atomic checkpoints and 1,600 terminal rows, with 3,200 rows total.
11. **Completed:** validate artifact integrity and run the preregistered paired
    analysis; no primary faithful-edge comparison passed the Holm-adjusted
    cluster sign-flip threshold.
12. **Open:** establish denominator-compatible baselines and external validity
    on a propagation-aware benchmark before making a broad performance claim.

## Pilot acceptance criteria

- Exactly 28 frozen cases spanning both primary systems and RE1/RE2/RE3.
- Four primary treatments for Gemma 3 4B and Qwen3 8B.
- Exactly one result per case, treatment, and model.
- Zero missing prompt, context, manifest, model, or response hashes.
- Combined parse/schema/inference failure rate below 5%; otherwise repair the
  protocol and restart the pilot under a new configuration hash.
- No accuracy-based tuning or condition removal after inspecting pilot labels.

## Frozen topology provenance

RCAEval does not publish one static application topology in its evaluation
package. The frozen OB and TT artifacts use only spans from 300 to 30 seconds
before injection in held-out RE2 repetition-1 cases. Parent/child edges retain
case, unique-trace, and span support. Candidate nodes come from those same
calibration metric schemas: 11 for OB and 68 for TT. Trace-unobserved candidates
remain explicit isolates. The sole alias is `frontendservice -> frontend`.

The topology artifacts record the manifest hash, per-system calibration
selection hash, candidate-vocabulary hash, edge evidence, and full topology
hash. Exact directed-degree and weak-component preservation are tested for the
shuffled control.
