# Cycle 2 iteration 9 completion

Run: `experiments/runs/cycle2-iteration09-size-v1`. Installed Gemma4B/12B,
same frozen evidence/neutral prompt/alphabetic claim schema, context8192/output512.
All four smoke requests passed (4B6.54/4.00s;12B11.25/11.49s). The first4B
diagnosis completed in17.30s: correct origin, incorrect compliance claim and inconsistent
attribution as before. The first12B diagnosis hit the predeclared60s socket timeout.
Batch halted with no retries: six calls sent, two diagnosis jobs not sent.

This is an **incomplete model-size comparison**, not evidence that12B has worse RCA
accuracy. Operational completion is1/4 assigned diagnoses: one4B completed, one12B
timed out, remaining12B and4B were not run under the fail-stop policy. Machine-readable
false scores on uncompleted rows mean no successful outcome, not observed wrong
answers. No12B answer exists to assess quality. Tiny smoke is insufficient to predict
full-packet latency. Do not extend deadlines retroactively or discard these failures.

Validation:88 focused tests passed (25 runner/claims/deadline including mocked model
routing;63 executable/snapshot/envelope). VM stayed stopped; no production change.
Exact requests, both model digests, copied sources and all available responses retained.
A client timeout does not prove backend cancellation; check idle/unloaded state before
starting any VM or new batch. Keep future runtime recovery separate from efficacy.

Next: resume offline observable-demo integration: inspect pinned source/deployment
mapping and choose a reproducible mechanism with independent recovery assertions.
Do not spend more iterations tuning the two synthetic cases. Any future12B run needs
a new prospective latency/compute protocol; no silent retry. Continue useful offline
work without pausing the whole cycle solely because larger-model inference is blocked.
