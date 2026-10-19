# ARIA claim-to-evidence register

Audit: cycle5 iteration24, 2026-10-01. This register does not replace frozen
manuscripts or change experimental outcomes. Readiness: **not submission-ready**.

## Keep the research questions separate

| Study/claim | Evidence | Defensible interpretation and boundary |
|---|---|---|
| Structural context improves service localization | [Frozen topology manuscript](generated/confirmation-v1/paper_v4_working.md) | Tested matched context conditions on400 incidents. Planned faithful-versus-label/shuffle contrasts do not establish an advantage. Nonsignificance is not equivalence; graph perturbation strength and coverage constrain interpretation. |
| Larger models cross a reasoning threshold | Same manuscript and its12B follow-up | Within-family comparison is narrower than cross-family rankings; reported interactions do not establish a capacity threshold. Do not reuse the superseded v3 threshold narrative. |
| LLM accuracy demonstrates novel reasoning | [Summary/order diagnostics](../docs/experiments/summary-order-completion-2026-09-21.md) | A deterministic first-summary-metric rule localizes288/400. This is a necessary information baseline, not proof that models use that rule or never add value. Include it in a future manuscript version. |
| BARO baseline is unambiguous | [Row-level reconciliation](../docs/experiments/cycle5-iteration-25-results.md) | Resolved: all800 archived rows match inputs, predictions and rankings. Old selected20 is the later selected_ranked307/400, not selected_original309/400. No scoring discrepancy; label column ordering explicitly in future tables. |
| An evidence checklist improves commit attribution | [Cycle4 narrative](cycle4_pilot_narrative.md) | Five exposed paired cases, both arms3/5 correct commit, opposing wins and extensive forced finalization. No demonstrated superiority or representative generalization. |
| Real code-aware diagnosis is feasible | [Cycle5 synthesis](../docs/experiments/cycle5-iteration-22-results.md) and its generated artifacts | Ordinary agent identified local code corruption, local data corruption and an externally sourced lock mechanism. Three selected development cases are not a population accuracy estimate. |
| ARIA integrates multiple modalities better than existing agents | Same synthesis | No distinct ARIA treatment was compared in cycle5. No metrics retrieval in these three trajectories; external case used neither source retrieval nor application commit history. Availability is not demonstrated use or marginal value. |
| The framework repairs incidents | [SQL outcome controls](../docs/experiments/cycle5-iteration-23-results.md) | Evaluator-specified PostgreSQL controls show acquisition timeout can produce a faster error while transaction termination releases the lock. These are not agent-selected/executed fixes and do not validate general repair safety. |
| Developers save time | Cycle5 recorded API durations/tool counts | API latency is not end-to-end investigation time or human time saved. No human comparison was run. |
| Checksums/test counts prove RCA quality | Frozen manifests and software tests | They support reproducibility and implementation validity, not correct causal attribution or useful remediation. |
| Source, telemetry and guardrails constitute novelty | [Prior-work checkpoint](../docs/experiments/cycle5-iteration-14-results.md) | PRAXIS, EviRCA, diagnosis-to-action and agent benchmark work substantially overlap these broad ideas. No defensible distinct method contribution established by this cycle. |

## Manuscript disposition

- `paper_v3_submission.md`: already marked superseded; preserve as history, not a
  source of current headline claims.
- `generated/confirmation-v1/`: frozen topology study, not the current code-aware
  incident study. Hash consistency validates preservation, not completeness of
  later research. Its generator does not incorporate the later summary/order
  diagnostics. Do not regenerate into this frozen directory.
- `cycle4_pilot_narrative.md`: useful negative pilot account; cycle5 feasibility
  must not be appended as if it were additional matched treatment cases.
- `ARR_READINESS.md`: historical entries retained, current scope now explicit.

## Most useful next research, not more volume

BARO variant mapping is now reconciled from saved predictions and generator
inputs (iteration25). This closes a reporting gate, not a new efficacy experiment.

For a future method study, declare a specific decision failure and intervention
before buying more runs. An admissible question is whether an explicit
action-verification stage improves successful, non-regressing mitigation over an
ordinary agent with the same tools, source access and total budget. Existing
diagnosis-to-action work means this question is a candidate test, not a novelty
claim. Reject the intervention if ordinary agents already satisfy the endpoint.

Use diverse independently sourced mechanisms and no-code controls, development
versus untouched evaluation families, exact deployed revisions, pre-decision
evidence, nuisance commits, and recovery/regression oracles kept out of model
inputs. Score service, mechanism, commit applicability, supported evidence,
abstention, executed recovery and cost separately. Compare actual usable
remediation, not plausible prose. Human time-savings requires a separate study.

Do not freeze or spend on this design until prior-work differentiation, executable
comparison, cluster/sample-size rationale and the remaining total budget agree.
The current three exposed cases cannot be relabeled held out. A rigorous negative
result or benchmark audit is preferable to claiming an unmeasured ARIA advantage.
