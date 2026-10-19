# Iteration 18: both configuration baselines correct; no checklist advantage

The prospective ordinary/checklist pair completed on the identical frozen library.
Both reports correctly named configuration as cause, frontend as origin, the full
candidate config commit, affected service frontend, and restore_configuration
targeting frontend. Both proposed restoring `currency:7001` rather than changing
catalog data, rolling back application images or restarting the currency service.
Both retained healthy USD observations and proposed verifying USD and EUR afterward.
No intervention was executed by either agent.

| Arm | API requests | Tool calls | Trace queries | Estimated USD | API seconds |
|---|---:|---:|---:|---:|---:|
| Ordinary | 4 | 9 | 1 | 0.073039 | 21.560 |
| Checklist | 4 | 9 | 0 | 0.076483 | 17.950 |

Cost total0.149522USD. Existing ledger now estimates1.022002USD actual,0.13USD
unresolved reserves,3.847998USD remaining from the original5USD authorization.
API durations exclude tool/local time and are not estimates of developer time saved.
One paired development case permits no significant accuracy/cost advantage claim.

## Every-output review

Ordinary used configuration history, windowed raw frontend errors and reference
product-routing source to explain the conversion-only failure. It retrieved one
healthy baseline trace, not the failing trace, and did not complete the serving
instance/endpoint chain. Its uncertainty statement explicitly distinguishes a
matching configuration commit from proven deployment provenance and reference
source from a verified running binary. Its mitigation and post-change checks are
operationally plausible and appropriately scoped.

Checklist used runtime image sameness and unchanged database snapshots as alternative-
cause checks. It did not retrieve frontend error logs, reference source or a failing
trace. It explicitly says the failing trace is not yet linked to a serving instance
or outbound endpoint and makes confirmation a pre-intervention check. This is a
correct likely diagnosis with incomplete verification, not a fully grounded trace
reconstruction. It avoids asserting that the named downstream currency service is
itself broken. The report's conditional mitigation is sensible given its evidence.

All10 primary citation ranges in the evidence arrays were actually delivered; all
returned document lines matched the frozen library. Secondary ranges and prose were
reviewed against retrieved intervals: ordinary's additional request/source ranges,
checklist's additional database/config ranges, and its limitations citations were
available. Citation delivery is not itself proof of causality. Both reports preserve
source-image uncertainty and do not use recovery knowledge.

An important harness qualification: both final requests had tools disabled because
the common36KB context-finalization threshold had been reached; final serialized
payloads were38,912 and37,318 bytes, below the60KB hard bound. Thus the unfinished
trace investigation is partly budget-conditioned. Do not attribute it solely to
model incapacity or conclude the checklist voluntarily ignored every remaining
verification step. Raw paginated JSON has acquisition overhead. No threshold was
changed and no same-case paid retry was performed after inspecting answers.

## Reproducibility and tests

The existing runner adds only an explicit `--cycle4-config` mode, loading the frozen
iteration17 library and prospective operational-report contract. Legacy data/code
modes and old results remain unchanged. Provider schema excludes uniqueItems while
local validation still enforces uniqueness and cross-field rules. Official OpenAI
documentation was checked for model/structured-output support and conservative
pricing; the original gpt-6-sol/low/default configuration was retained.

Outputs: `experiments/runs/cycle4-iteration18-{ordinary,checklist}-config-v1/` with
exact inputs, tool results, predictions, source snapshots and budget accounting.
`scripts/audit_cycle4_config_pair.py` freezes both predictions before reading the
configuration oracle; its exclusive output is
`experiments/runs/cycle4-iteration18-config-audit-v1/`. The audit verifies endpoint
fields, library equality, delivered-line integrity and primary citation ranges;
manual semantic limitations above are not hidden inside a single automated score.
27focused runner/contract tests passed; full suite639passed1skipped in23.44s.

## Decision

This supports the practical feasibility of a strong ordinary tool-using model, not
a novel ARIA method. No additional orchestration is justified by this result alone.
Do not rerun this easy case to manufacture a gain. Next examine results across the
code/data/config controls and decide whether a prospective conflicting-evidence or
mixed-rollout case tests a distinct deployment-applicability question. If no genuinely
discriminating, independently evaluable case is feasible, prefer an honest scoped
negative study over claiming generic grounding or verification as new research.

Testing-strategy and documentation kept model outcomes separate from software tests;
OpenAI Docs informed the API compatibility/pricing check. No VM active, no unresolved
new calls, no executed model repair, no human-time or publication-readiness claim.
