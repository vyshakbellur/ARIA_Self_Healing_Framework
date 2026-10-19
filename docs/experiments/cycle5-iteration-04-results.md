# Cycle5 iteration4 — shared-budget integration and diagnostic design

Question: do visible deployment references make exact-record lookup operationally useful without treating deployment as proof of cause? Alternatives: unresolved references, too many candidate deployments, accounting bypass or a navigation improvement sufficient for a bounded diagnostic. Acceptance: all selected references resolve without oracle access; raw and structured operations share call/byte budgets; inference remains gated until routing and cost preflight.

Visible-only audit, exposed011–015: deployment record counts3/4/4/33/21; distinct commit references3/4/4/29/17; zero unresolved references. Deployment JSON sizes526/698/733/5633/3527 characters. Fields are commit_sha,service,timestamp,version. This checks referential integrity, not the completeness or causal relevance of deployment metadata.

Added opt-in `StructuredExternalEvidence`, inheriting verified snapshot loading from the unchanged cycle4 adapter. commit_page/commit_record use only verified context/commits.json. Raw and structured requests charge the same session counters; invalid requests charge calls, response-byte overflow delivers no evidence, and audit entries record response hashes. Model tool schema/routing is not wired yet. Host/private objects must never be exposed as model capabilities.

Tests cover shared counters, exact spans, source mutation, unsupported structured schema with raw fallback, invalid fields/IDs, call and byte exhaustion. Targeted48passed; full regression688passed1skipped in22.33s. No new software-test failures in this iteration.

Offline integration replay read deployments through the session, then fetched every distinct referenced commit through exact lookup. Case011:4calls4338bytes;012:5calls4939bytes;013:5calls5597bytes;014:31calls29710bytes;015:18calls17880bytes. Replay used a50-call ceiling solely to measure exhaustive cost; this is not a model experiment or a change to the existing32-call runner. All records found and total delivered bytes reconciled with audit. No evaluator files read. JSON wrapper/history overhead means these byte totals are not model context size.

Conclusion: integrity/accounting gate passes; exhaustive deployed-commit inspection is not an efficient policy for014. Do not filter away undeployed/unknown sources or infer causality from recency. Exact lookup is a useful capability but not a novel method or demonstrated diagnostic gain.

Wrote [prospective development diagnostic](../research/cycle5-navigation-diagnostic.md): two fresh ordinary trajectories on exposed015, raw versus raw-plus-structured navigation, same other settings/budgets. Primary diagnostic endpoint is complete culprit-diff retrieval, scored only after predictions freeze. A higher-budget control is a separate conditional follow-on, not bundled into treatment. This is a proposed feasibility test, not confirmatory research. Execution waits for tool-routing/fake-model tests and official pricing/budget preflight; no paid calls this iteration.

Next: finish that bounded execution preflight as one substantive step and run only if affordable, otherwise pivot to native baseline/full-repository feasibility. Do not spend the campaign entirely on the snapshot adapter. Native strong LLM reproduction and independent full-repository incidents remain required. Cost0; existing$5 ledger unchanged.
