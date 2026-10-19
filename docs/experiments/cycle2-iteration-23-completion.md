# Iteration23 completion: alternative model localizes but does not explain cause

Audit `experiments/runs/cycle2-iteration23-model-audit-v1/audit.json` records
Ollama0.31.1, installed templates/default parameters/model details. No custom system
prompt reported. Gemma template renders system messages as user turns; Qwen's template
has separate system handling. Temperature0 supplied by runner overrides recorded
defaults. This is not evidence that template behavior caused Gemma's errors; rendered
backend prompt was not independently captured or experimentally compared.

Qwen3:8b Q4_K_M,think=false,32K context,768output,temperature0,120s deadline.
Thinking control checked against https://docs.ollama.com/capabilities/thinking and
installed template's explicit no_think branch. No model configuration mutated.
Run `experiments/runs/cycle2-iteration23-qwen-diagnosis-v1`, four calls,2 smoke and
2 diagnoses completed. Model unloaded; VM stayed stopped.20 tests passed in0.12s.
Testing-strategy skill guided preflight. Qwen-specific wire behavior is captured
but lacks its own mocked branch test. Exact selected packet equals iteration22.

Artifact-derived structural analysis: both origin=product-catalog, valid reference
IDs, baseline cites source resources and structured does not. Input9595/9661tokens;
62.89s/62.94s. Different tokenizer,family,size,template and reasoning mode prevent
attributing differences solely to size. One known development case, fixed order.

Manual nonblinded semantic review: baseline mechanism=database.query and generic
SQL-injection mitigation, despite no injection evidence. Structured mechanism=
feature-flag-induced-response-mutation with flag-disable advice. Neither identifies
the conditional multiplication in parseProductRow, explains DB101 vsAPI10100 units,
or supplies a verified relevant remedy. Correct service names do not equal supported
RCA. Critical causal/mitigation support absent; no fix executed.

Evidence-design gap: collection gate checked catalog failure flag off, but the model
packet does not include explicit flag-state evidence. An uncertain model should ask
for it rather than claim flag causality. This omission limits assessment of flag
reasoning and shows implementation/context completeness still needs work. Existing
code evidence nevertheless supports the arithmetic mechanism; packet is not a fully
realistic enterprise investigation. Preserve original inputs and both results.

Next24: external benchmark eligibility and current primary-source overlap check,
plus documented readiness gaps; do not call this external replication already done.
25: artifact-derived synthesis and stop automation regardless of outcome.23/25 done.
