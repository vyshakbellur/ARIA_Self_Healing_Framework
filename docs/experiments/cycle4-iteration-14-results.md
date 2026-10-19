# Iteration 14: midpoint review and trace-population falsification

## Decision

ARIA has not demonstrated a publication-worthy method advantage. Do not scale the
single malformed-trace example into a claimed benchmark contribution. Continue the
campaign, but prioritize diagnosis and actionable, tested remediation over a new
verification-agent architecture. Existing frozen results remain unchanged.

## Question and competing explanations

Does the case001 identity conflict represent a recurring, diverse evidence-handling
challenge, or primarily repeated benchmark construction? A real recurring mechanism
would justify investigating its effect on agents. Repeated shorthand alone would
not justify a paid multi-agent comparison or claims about production prevalence.

## Minimal test and result

Read only visible `traces.json` for all 36 already-exposed RootCauseBench development
cases through the existing hash-validated evidence adapter. Do not read evaluator
labels, repair records, or rerun models. The structural checker found 3,411 records:

| Structural observation | Records | Cases containing it |
|---|---:|---:|
| Declared root | 1,099 | 35 |
| Same-trace parent observed | 2,274 | 29 |
| Parent unspecified | 29 | 12 |
| Parent candidates only in another trace | 9 | 8 |

Eight cross-trace observations repeat exactly the child identity pattern
`trace_id="same", span_id="b1", parent_id="a1"` at `/records/1`: cases001,
006,011,016,021,024,026,034. The ninth is case034 `/records/4`, trace `base2`,
span `z2`, parent `z1`, whose candidate parent is in another trace. These are
structural observations, not adjudications of the benchmark author's intention.
Literal `same` may denote shorthand; the checker must not silently substitute a
different identifier. Missing parent fields are not evidence of broken tracing.

This finding weakens rather than strengthens the case for a diverse new failure
benchmark. Eight case IDs are not eight independent mechanism replications.
Same-trace links do not establish causal propagation or responsible commits.

Artifacts: `experiments/runs/cycle4-iteration14-trace-population-v1/{audit,summary}.json`,
including every original trace-file hash and frozen runner/checker/adapter sources.
Runner: `PYTHONPATH=. .venv/bin/python scripts/cycle4_trace_population.py`.
Output directory is exclusive; no prior artifacts overwritten.

Initial census hit the adapter's default response-byte cap before writing output.
The offline-only census limit was increased to 8 MiB and 1,024 calls per case;
model-facing evidence budgets are unchanged. This was an audit harness limit,
not an incident or model failure. Focused integrity/evidence suite:29 passed.
No new model calls or API charges; VM remains unused. This is one substantive
scientific checkpoint, not 36 diagnosis experiments.

## Prior-art gate

- [DiagGuard / Beyond Fault Localization](https://arxiv.org/html/2608.21310v1)
  already studies discrepancies between correct endpoints and diagnostic quality,
  including unsupported inference, and proposes grounding plus verification.
  Therefore neither our case001 observation nor adding a verifier establishes novelty.
- [EviRCA](https://arxiv.org/html/2609.19825v1) already separates evidence extraction
  from reasoning. Deterministic evidence cards and read-only extraction are not a
  defensible standalone ARIA contribution.
- [R2Act](https://arxiv.org/html/2607.04623v1) evaluates diagnosis-to-action reasoning,
  typed action validity and live recovery. Merely checking a proposed action, or
  arguing diagnosis accuracy differs from recovery, is also insufficient.

These are inspected primary-source claims, not canonical implementations reproduced
in this iteration. Existing PRAXIS/RCAFlow/OpsHarness comparisons remain relevant;
this checkpoint does not claim an exhaustive absence of closer prior work.

## Next experiment gate

The operational question remains: does explicit evidence applicability improve
correct code/change attribution and safe action selection when deployment, request,
and repository evidence conflict, beyond a strong ordinary coding agent?

1. Freeze a prospective output contract: exact service IDs separate from impact
   prose; action category separate from proposed fix; `no_code` distinct from
   `unknown`. Preserve iteration12's original free-prose outputs and scores.
2. Admit a distinct executed dependency/configuration fault with source history,
   deployed-version identity, noisy logs and independent business-outcome checks.
   Reuse the existing public application if it exposes the required mechanism;
   do not replace it just for a newer repository name. Preflight evidence sufficiency
   before generating another fault. Do not use RootCauseBench snippets as if they
   were a runnable full repository.
3. Compare ordinary and checklist agents first, with identical tools, evidence,
   model and resource ceilings. If both succeed, report a negative advantage result
   and do not manufacture difficulty after inspecting their answers.
4. Only after a credible failure, compare an applicability policy with a simple
   deterministic integrity-warning baseline. All arms receive identical raw
   evidence and access to the same integrity information. An information-access
   ablation must be labeled separately from a reasoning-policy comparison.
5. Score root cause, supported attribution, unsupported claims, retention of valid
   claims and abstention separately. An abstain-on-everything policy must lose
   useful coverage. Grade proposed action and actually executed recovery separately.
6. Freeze any subsequent independent evaluation before execution. Public exposed
   controls, mutated variants and repeated requests are not independent held-out
   incidents. Report clustered uncertainty only when the cluster count supports it;
   small pilot results remain descriptive.

Falsification: if the ordinary/checklist or simple warning baseline matches the
policy on attribution and useful coverage, reject the claimed method advantage.
If a distinct runnable fault cannot be admitted, report the missing evidence rather
than substituting synthetic counts. An evaluation/reproducibility contribution is
still only a candidate until it provides independent, reusable insight beyond
existing work. No human time-saving or autonomous production-repair claim is supported.

Testing-strategy kept structural tests separate from agent efficacy; documentation
kept the negative result, resource failure and next decision gates explicit.
