# Iteration21 completion: localized comprehension succeeds

Frozen run: `experiments/runs/cycle2-iteration21-local-probes-v1`.
Five calls (two successful smokes, three independent successful probes), no retries,
no VM, model unloaded afterward.31 tests passed in0.19s. Testing-strategy skill guided
probe inventory, exact resource preservation and existing fail-closed runner checks.

Artifact-derived analysis after prediction freeze:

| Probe | Input tokens | Seconds | Result |
|---|---:|---:|---|
| Database rows |400 |8.90 |2/2 rows exactly matched product ID,units,nanos |
| HTTP responses |3105 |21.77 |6/6 rows matched, including repeated responses |
| Whole catalog source |5909 |19.84 |Go,parseProductRow,units>=100 multiply100 correctly explained |

Database/API scoring uses multiset equality against captured evidence, not model
confidence. Source explanation assessment is manual/nonblinded; it also correctly
mentions currency and nanos preservation. No final diagnosis or proposed repair was
requested, so status completed_diagnoses=0 is expected and not runtime failure.

This contradicts a blanket claim that this model cannot read the available values
or arithmetic. It does not establish long-context length as the sole cause: inputs,
task focus and explicit schema/wording all changed. Model could succeed because the
questions direct attention to relevant data. These are developer-selected diagnostic
probes, not an autonomous acquisition policy or external RCA benchmark.

Next: a bounded staged retrieval/synthesis pilot. Preserve whole source and exact
observation bindings, provide raw source pointers alongside any intermediate claims,
never correct model outputs using evaluator labels. Compare the integrated report
against the ordinary same-evidence baseline with acquisition/inference cost included.
Retain earlier failures and state that source/DB probe selection is currently scripted,
not demonstrated autonomous service/repository discovery.22–25 must prioritize an
integrated result, external feasibility and honest synthesis rather than scale claims.
21/25 complete, four substantive iterations remain.
