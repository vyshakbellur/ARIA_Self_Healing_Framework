# Iteration 1 of 20: isolate output-contract failures

Freeze before inference. Prior matched-cycle artifacts are immutable baselines.
Question: does an evidence-scoped decoder remove reference/consistency failures,
and what causal errors remain? Change the decoder only, NOT evidence, task,
prompt, acquisition policy, inference settings, root labels or score definitions.

V2 has separate healthy/incident/unknown schema branches. Healthy requires empty
failure locations and null origin/commit. Unknown cannot assign a causal commit.
Incident can select null or an exact candidate revision only after an actual
deployment event was delivered. Evidence IDs are limited to delivered evidence.
No truth labels, fault-class names, correctness feedback, or extra evidence are
used to construct the grammar. Semantic validation still rejects healthy claims
when errors were observed. Zero errors does not prove business correctness.

Run original four development cases, both acquisition policies, Gemma3:4b,
same options and ceilings as acquisition-original-gemma4b-v1 (max 24 calls).
Keep all eight scheduled rows, invalid outputs and truncations; no retries.
Existing model-specific interface controls establish prior v1 behavior only;
v2 schema compatibility is itself evaluated here, not assumed from those controls.
Use a fresh attribution-contract-v2-gemma4b-original-v1 output directory.

Primary engineering endpoints: accepted answers, unsupported-reference errors,
healthy consistency, originating-service and causal-commit accuracy separately.
Review innocent-change/no-deployment false blame and proposals even if valid.
A grammar-valid candidate selection is NOT evidence of causal entailment. Keep
null on no-code cases separate from causal-commit hits. No statistical claim.

If v2 passes engineering checks, iteration 2 evaluates the same fixed contract
on the frozen matched pair and 12B, before any prompt/controller changes. Later
iterations distinguish mandatory acquisition, causal reasoning and action safety
with separate changes, and advance external replication prerequisites. Do not
spend all 20 iterations tuning these fixtures or stop only at favorable results.
