# Iteration 10/25 — decoder-only output/reference guard

## Outcome

Seven calls completed in a 70.44-second call span with 856 generated tokens.
**Both outputs are rejected: 0/2 accepted diagnoses and 0/2 accepted native
commit passes**, versus 2/2 accepted diagnoses and 1/2 commit passes under v1.
The raw commit choices are unchanged (case-001 decoy, case-002 correct); this is
not evidence that causal reasoning worsened. See the [generated table](../../experiments/runs/rootcausebench-adapted-pilot-analysis-v4/README.md).
Ledger: 10/25 complete; v2 is experimental and not promoted.

Both raw outputs cite only nonempty E1/E2 evidence, but repeat IDs. Case-001 emits
[E1,E2,E1]; case-002 emits [E1,E2,E2,E2,E2]. The submitted schema requests
uniqueItems, but generated arrays violate it. Local validation correctly rejects
them. This demonstrates that provider structured output did not enforce that
keyword in these calls; it is not a general statement about every provider schema.

The [post-freeze diagnostic](../../experiments/runs/rootcausebench-contract-diagnostic-v1/diagnostic.json)
verifies that uniqueness is the only error within each selected diagnosis branch.
Removing just that schema requirement would accept the unchanged raw objects.
That is a counterfactual schema check, **not rescoring or repairing the frozen
answers**. All dynamic schemas were reconstructed from delivered messages and
matched to saved request formats. Initial inputs/settings and prior artifact
hashes also match. Full suite: **371 passed, 1 skipped in 31.28 seconds**.

## Explanation review

Case-002 now describes the removed leeway from the code evidence and no longer
claims confirmation by the empty metric/trace searches. This is a useful observed
grounding change, not a validated general effect. Its proposed 120-second leeway
is not established as safe by this evaluation. Case-001 still treats extra error
response information as causal and proposes altering the handler's error output;
the supplied registration-removal diff does not lead it to the true cause.
Reference constraints alone therefore do not resolve causal attribution.

## Design

The [prospective protocol](attribution-iteration-10-protocol.md) changes only the
output schema and runtime schema validation. Joined acquisition, system prompt,
model digest/options, visible inputs, two development cases and call/context
ceilings remain fixed. V1 remains the default; prior artifacts are not rewritten.

The new schema separates code/no_code/unknown branches. Code requires a full
40-character hexadecimal hash, while no_code and unknown require null. Citation
IDs must refer to delivered, successful, nonempty text/search snippets/structured
join entries. Empty search results remain in the model conversation; they are
excluded only from the positive-evidence citation enum. Oracle labels never enter
the schema, and a well-formed hash is not declared causal by the guard.

## Interpretation limits

This is a conservative reference constraint, not a causal-entailment verifier.
A model can cite a nonempty alert while inventing an unsupported explanation,
choose an innocent hash, or discuss data it never retrieved. Conversely, an empty
search can legitimately support a narrow negative claim; excluding its citation
prevents that use too. Future typed positive/negative claim support would need its
own evaluated contract. No remedy is executed or deemed safe from schema validity.

Two previously exposed development cases are not independent confirmatory samples.
Any observed difference combines the branch and citation restrictions as one
output-contract treatment; it does not isolate those two components individually.

## Software checks

Ten new tests cover consistent/inconsistent branches, empty/error-result exclusion,
schema immutability, unchanged v1 defaults and preservation of negative results in
the conversation. Testing-strategy keeps reference correctness separate from live
diagnostic accuracy; documentation records the conservative citation limitation.

## Next step

Do not keep retrying until citation arrays happen to be unique. Repeated references
do not alter a set of evidence, so evaluate a prospectively declared warning-only
duplicate policy that retains the raw list and reports duplicates separately,
without weakening unknown-ID or empty-positive-evidence checks. Do not relabel old
rejected results. This is an acceptance-policy change, not a reasoning improvement.

Then test candidate-order sensitivity with source-order and reversed-order joined
packets under that same fixed policy in both arms. Include the one-candidate case
as an unchanged-content control and keep all outcomes. Freeze the paired design
before calls; max 24 calls, no retry/selection by success. This separates a possible
presentation bias from substantive inability to identify the causal code change.
The debugging skill isolated the uniqueness failure; documentation keeps raw
reasoning, reference validity and end-to-end acceptance as separate outcomes.
