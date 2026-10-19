# ADR-0001: Reuse RCA Benchmarks and Study Context Fidelity

**Status:** Accepted for implementation
**Date:** 2026-09-04
**Deciders:** ARIA research project

## Context

ARIA currently contains a custom RCAEval reader, custom ground-truth parsing,
custom metrics, hard-coded topology summaries, and one-off experiment scripts.
This makes results difficult to compare with the benchmark's official baselines
and creates avoidable validity and reproducibility risks.

The research landscape has also moved beyond the original positioning:

- RCAEval now provides nine datasets, 735 cases, canonical readers, indexed
  ground truth, and reproducible metric-, trace-, and multi-source baselines.
- OpenRCA provides an LLM-agent evaluation harness over large enterprise
  telemetry and focuses on tool-mediated evidence retrieval.
- TORAI studies RCA under incomplete trace-derived service call graphs.
- GALA+ already uses graph-guided one-hop investigation and multimodal evidence.
- DiagGuard studies grounding and verification over diagnostic trajectories.
- The FSE 2026 fault-propagation-aware benchmark shows that older public RCA
  benchmarks can be too easy and provides a harder external evaluation artifact.

Consequently, implementing another dataset reader, graph-guided agent, topology
pruner, or generic verifier would duplicate existing work.  ARIA needs a narrower
research question that existing frameworks do not answer directly.

## Decision

ARIA will become a thin, reproducible experimental layer over official benchmark
frameworks.  Its primary research contribution will be a controlled study of
**context fidelity** in LLM-based microservice RCA:

> Does a model use dependency-edge semantics to localize root causes, or does
> apparent improvement come from service labels, prompt length, position, or
> plausible but incorrect structural context?

The initial factorial treatments will be:

1. telemetry only;
2. service labels only;
3. faithful topology;
4. shuffled topology edges;
5. reversed topology edges;
6. one-hop faithful topology;
7. token-length-matched irrelevant context.

All treatments will share frozen cases, model settings, prompt instructions,
output schemas, and token-budget policy.  Per-case paired outcomes will be saved.

ARIA may later add an evidence-admission policy, but only after the factorial
study shows that context utility is predictable on held-out cases.  The policy
is not assumed to be a contribution in advance.

## Reuse, Adapt, and Build Boundaries

### Reuse without reimplementation

- **RCAEval:** dataset downloads, Parquet/legacy readers, case index, injection
  timestamps, ground truth, baseline algorithms, and benchmark-native ranking
  semantics.
- **FSE 2026 propagation-aware artifact:** external hard-benchmark cases and its
  reviewer-facing validation workflow.
- **pytest:** unit, contract, regression, and artifact-consistency tests.
- **SciPy:** paired statistical tests and confidence-interval primitives where
  applicable.
- **Ollama API:** local model execution, with every generation option explicitly
  specified and persisted.

### Adapt through thin interfaces

- Convert canonical benchmark cases into a versioned ARIA `CaseRecord` without
  reparsing ground truth from directory names.
- Convert ARIA ranked predictions into benchmark-compatible result records.
- Map each benchmark's component granularity to an explicit evaluation policy.
- Preserve modality availability rather than fabricating absent telemetry.

### Build in ARIA

- Immutable experiment and case manifests.
- Deterministic context-treatment generators.
- Prompt and context hashing, model-digest capture, and execution provenance.
- Independent service localization, fault classification, and joint metrics.
- Paired treatment analysis and manuscript-table generation.
- Context-fidelity measures and, only if supported, an evidence-admission policy.

### Explicitly out of scope for this study

- A new generic RCA benchmark framework.
- Reimplementations of RCAEval baselines.
- A new multi-agent orchestration framework.
- Claims of validated remediation or closed-loop self-healing.
- Treating arbitrary service-touching commits as causal changes.
- Replacing Sock Shop merely because its application repository is old.

## Options Considered

### Option A: Continue the custom ARIA benchmark stack

| Dimension | Assessment |
|---|---|
| Implementation effort | Medium |
| Comparison validity | Low |
| Reproducibility | Low |
| Novelty | Low |

**Pros:** Minimal short-term integration work.

**Cons:** Duplicates canonical readers and evaluators; preserves known metric,
ground-truth, timing, and provenance problems.

### Option B: Adopt a general agent-evaluation framework immediately

| Dimension | Assessment |
|---|---|
| Implementation effort | High |
| Comparison validity | Medium to high |
| Reproducibility | High |
| Fit for current single-pass study | Medium |

**Pros:** Strong sandboxing, trajectory capture, and agent-level evaluation.

**Cons:** Adds substantial machinery before the single-pass context hypothesis is
validated. OpenRCA/Inspect-style integration remains valuable for a later agentic
replication.

### Option C: Thin adapters over official RCA frameworks

| Dimension | Assessment |
|---|---|
| Implementation effort | Medium |
| Comparison validity | High |
| Reproducibility | High |
| Fit for the research question | High |

**Pros:** Preserves benchmark comparability while concentrating new code on the
actual context-fidelity contribution.

**Cons:** Requires versioned adapters for more than one external benchmark and
careful handling of differing root-cause granularities.

## Trade-off Analysis

Option C is selected.  It avoids spending the implementation window recreating
dataset infrastructure while keeping the first experiment smaller and easier to
audit than a full agent framework.  OpenRCA-compatible agent evaluation remains
a later external-validity track rather than the primary implementation path.

RCAEval RE1 is retained as a legacy comparison, but the principal evidence will
include RE2/RE3 and the propagation-aware external benchmark.  This addresses the
known simplicity of RE1 without discarding comparability.

## Test Strategy

### Unit tests

- Every context transformation preserves the node set unless its specification
  explicitly says otherwise.
- Shuffling preserves edge count and changes at least one edge when possible.
- Reversal exactly reverses every directed edge.
- Label-only and irrelevant controls satisfy their content contracts.
- Service and fault metrics follow their independent truth tables.

### Contract tests

- Official benchmark readers produce the expected case count and required fields.
- Ground truth is loaded from canonical metadata, never inferred from filenames.
- Every selected case has a stable identifier and content fingerprint.
- All treatments operate on the exact same frozen case manifest.

### Integration tests

- A bundled miniature fixture runs through load, transform, prompt, mock model,
  parse, score, and artifact emission.
- RCAEval baseline adapters and ARIA predictions use compatible service labels.
- A failed or malformed model response is recorded, not silently skipped.

### Experiment-regression tests

- Historical E3 recomputes to 60/74 service AC@1, 30/74 fault accuracy,
  and 23/74 joint accuracy.
- Generated summary tables equal aggregation over per-case records.
- Paper-facing values fail validation when their source artifact changes.

### Statistical checks

- Treatment comparisons are paired at case level.
- Confidence intervals respect repeated injections nested within services.
- Exploratory subgroup results are labeled and corrected for multiple testing.
- Conditional-on-detection and unconditional end-to-end results are separate.

## Consequences

- ARIA's codebase becomes smaller conceptually even while evaluation coverage
  grows: official frameworks own benchmark ingestion and baselines.
- The paper will no longer claim that generic graph augmentation is novel.
- A negative finding remains publishable: faithful topology may not outperform
  label-only or corrupted controls.
- Full OpenRCA integration and remediation evaluation move beyond the Wednesday
  milestone.
- External package and dataset versions must be pinned and archived in manifests.

## Evidence Required Before a Publication Claim

A context-fidelity claim requires all of the following:

1. more than 375 frozen cases across at least two benchmark regimes;
2. faithful, label-only, corrupted-edge, and length controls;
3. at least one within-family model-size comparison;
4. paired uncertainty estimates and raw discordant counts;
5. external validation on propagation-aware cases;
6. machine-verifiable linkage from every table value to per-case artifacts.

## Action Items

1. [x] Separate E3 localization, classification, and joint metrics.
2. [x] Add immutable experiment and result provenance schemas.
3. [x] Pin and integrate the official RCAEval package.
4. [x] Add a canonical `CaseRecord` adapter and miniature fixtures.
5. [x] Implement deterministic context treatments and their unit tests.
6. [x] Run and validate the frozen pilot before committing to an admission policy.
7. [ ] Integrate the propagation-aware reviewer artifact.
8. [ ] Generate manuscript tables exclusively from result artifacts.

## Primary References

- RCAEval repository: https://github.com/phamquiluan/RCAEval
- OpenRCA paper: https://openreview.net/forum?id=M4qNIzQYpd
- OpenRCA repository: https://github.com/microsoft/OpenRCA
- TORAI: https://doi.org/10.1145/3808137
- GALA+: https://arxiv.org/abs/2608.08968
- DiagGuard trajectory study: https://arxiv.org/abs/2608.21310
- FSE 2026 propagation-aware benchmark:
  https://conf.researchr.org/details/fse-2026/fse-2026-research-papers/171/
- Propagation-aware benchmark artifact: https://zenodo.org/records/19513398
