# Iteration19 completion: runtime passes, diagnosis fails

Frozen run: `experiments/runs/cycle2-iteration19-price-diagnosis-v1`.
Four calls: two smoke successes and two completed diagnoses. gemma3:4b,32K context,
temperature0,768output ceiling; no VM. Actual input counts29,994 baseline and30,059
structured, output373/471, elapsed80.06s/93.05s; both within120s deadline and recorded
context budget. Ollama reported no loaded models afterward. No retry or repair.
26 deadline/resource/packet tests passed plus frozen hash and schema validation.
The testing-strategy skill guided preflight checks; new runner lacks a complete
mocked end-to-end failure-path suite, a remaining implementation coverage gap.

Artifact-generated analysis confirms identical transmitted evidence/settings.
Both origins are wrong (frontend vs product-catalog); all cited observation IDs exist
but neither answer cites source resources. This illustrates valid citations without
causal support. No treatment effect estimate: one known authored development incident,
fixed arm order, not two independent cases. Predictions frozen before assessment.

Manual, nonblinded semantic assessment: neither explains units>=100 multiplied by100
or compares DB101.96 with API10100.96. Both alternatives propose a queue architecture
rather than an alternative cause. Circuit breakers/retries do not address the observed
silent price corruption. Both claim catalog implementation is unknown despite complete
main.go in resource s1, and omit business verification. No remedy executed or proven.
Stricter instructions alone did not improve this example.

Do not infer that the evidence hypothesis is disproved. The observed failure is
failure to use supplied evidence, with long repetitive structured context a candidate
contributor—not an established cause. Token counts under the limit are not independent
proof of backend context fidelity. The raw wire is preserved for inspection.

Next: controlled generic context compaction retaining all source files, all request
values and trace identities, with explicit source pointers; compare against this
frozen full packet, not handpicked fault lines. Predeclare diagnostic field-extraction
checks to distinguish evidence comprehension from final attribution. No silent
replacement of failed results or stronger claims.19/25 complete, six iterations left.
