# Iteration 11/25 — paired candidate-order diagnostic

Four predeclared jobs: case-001/source, case-001/reversed, case-002/reversed,
case-002/source. Both arms use warning-only duplicate citation contract v3:
preserve raw IDs and report multiplicity, retain nonempty/known-ID constraints
and code/no_code/unknown consistency. This is an acceptance-policy change, not a
reasoning gain over v2; never rescore prior runs as if they had used it.

Only the initial joined entry order differs between arms. Both arms share neutral
selection metadata (no source-order wording), all record contents/source hashes,
schema, system prompt, model digest/options, and inference/retrieval ceilings.
The one-entry case-002 must have identical initial messages across arms and is a
repeatability control, not an independent sample. No order labels enter prompts.

Use installed Gemma3 4B, six calls/job, at most 24 calls total, 60-second timeout,
12-minute start-call deadline, stop batch on transport failure, no retries. Freeze
all four predictions before parsing case truths. Analyze paired outputs, raw IDs,
native commit/service scores, requests, and full-input equivalence. Do not infer
population significance from two exposed development cases.

Offline tests: duplicate warnings without mutation, unknown/empty IDs still fail,
reverse preserves record content and source hashes, one-entry input invariance.
The result may support or fail to support a position-effect hypothesis; no tuning
until success. Preserve v1/v2/v3 pilot artifacts and do not execute recommendations.
