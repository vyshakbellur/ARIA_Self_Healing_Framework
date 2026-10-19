# Publication readiness follow-up, 2026-09-11

This addendum was written after inspection of the 400-case Gemma 4B/Qwen 8B
confirmation. It documents new work; it is not a retrospective preregistration.
The original two-model results remain the primary evidence.

## Sprint 1: compatible baselines

Reuse BARO from RCAEval 1.6.0, recording source and dependency hashes. Run the
exact 400 confirmation cases using the same 600-second pre/post windows and
calibration-frozen candidate vocabulary. Evaluate two predetermined input
variants: every candidate metric, and the 20 metric series present in the LLM
summary. Both use upstream preprocessing with system ID and
`dk_select_useful=False`. This is an adaptation to common benchmark conditions;
BARO still receives raw series while the LLM receives summaries.

Project metric rankings to exact service names and deduplicate in rank order.
Invalid/empty rankings and algorithm exceptions are terminal failures. Do not
infer a fault class from a metric name. Verify each recomputed prompt-evidence
hash against the existing LLM result before evaluating BARO. Summarize all 400
cases, including failures. Baseline comparisons are descriptive.

Completion: 800 terminal BARO rows, 400 matched evidence hashes, projection and
failure tests passing, and a generated comparison table. The independent
published LLM-framework baseline remains a separate open gate; existing ARIA
treatments are not renamed as that baseline.

## Sprint 2: within-family replication

Use Gemma 3 12B digest
`sha256:f4031aab637d1ffa37b42570452ae0e4fad0314754d17ded67322e4b95836f8a`
with runtime 0.31.1, temperature 0, seed 17, top-p 0.9, top-k 40,
context window 8192, max output 256, and thinking disabled. Reuse the existing
400 case IDs, telemetry, topology, four treatments, and ordering. First run a
four-treatment engineering smoke check on development case
`re1ob_adservice_loss_1`; accept on valid execution contracts, never accuracy.

This is a follow-up replication on already inspected case outcomes, not an
additional untouched population. Store it in a separate run directory. The
existing CLI labels the selection `confirmatory`; this refers to case selection,
not to a claim that this extension preceded inspection of the original results.

Report service, fault, and joint outcomes separately. For the two within-12B
service comparisons, use the existing 10,000 cluster bootstrap samples,
seed 29, cluster sign-flip test, and Holm correction as a separate follow-up
family. Fault and joint comparisons are exploratory. To assess scale, compare
the 12B-minus-4B treatment effects directly with cluster uncertainty; a significant
12B effect and nonsignificant 4B effect alone is not a size interaction test.
Two sizes do not identify a capacity threshold.

Engineering execution note: the first 12B smoke run produced one 300-second
timeout, followed by three successes (approximately 257, 23, and 27 seconds).
This is consistent with startup/loading contention but does not establish its
cause. Preserve v1 and repeat the development-only smoke in a new v2 directory
with the model warm. Do not count either smoke as evaluation evidence or retry
terminal failures within the subsequent 400-case scientific run.

The v2 engineering smoke passed: all four treatments succeeded and prompt/model
hash checks passed. Latencies were approximately 125, 12, 9, and 10 seconds.
The 400-case follow-up was subsequently launched in
`experiments/runs/context-fidelity-gemma12b-replication-v1`. Its completion is
tracked by `supervisor-status.json` and atomic per-case checkpoints.

Completion: 400 checkpoints, 1,600 terminal rows, frozen digest verification,
cross-size evidence/prompt identity, generated results, and interaction analysis.

## Sprint 3: external benchmark and published LLM baseline

Inspect the official FSE 2026 propagation-aware artifact and full-data access
before choosing cases. Verify that inputs contain raw telemetry and evaluation
labels rather than precomputed scores or reviewer demonstration outputs. Freeze
revision, license, modalities, timestamps, hierarchy-to-service mapping,
topology provenance, exclusions, and disjoint development/evaluation IDs before
running models. A reduced demonstration is an integration test only.

Select an existing published LLM framework only after checking its runnable
artifact, modality requirements, supported models, and cost. Report adaptations
and match cases, granularity, windows and failures where feasible. Do not compare
published aggregate scores from incompatible populations.

Completion: validated external adapter and frozen case contract, an external
evaluation with uncertainty, and a compatible published LLM baseline.

## Sprint 4: manuscript generation

Generate primary accuracy tables and effect plots from verified result/analysis
hashes. Describe the tested task as single-pass service diagnosis with controlled
structural context. Preserve separate service/fault/joint columns. Restrict
conclusions to the evaluated models, prompts, systems, and context treatments.
Autonomous remediation, MTTR, and operational safety have not been evaluated.

Completion: a manuscript whose numeric result tables have artifact provenance,
with explicit limitations, baseline adaptations, follow-up status, and no legacy
capacity-threshold or self-healing-effectiveness claims.
