# Iteration22: ordinary pilot censored by harness request limit

Artifact: `experiments/runs/cycle3-iteration22-ordinary-pilot-v1`.
Seven completed HTTP200 model calls,21 retrievals; no final report.
The eighth request failed local preflight because accumulated history exceeded60000bytes.
No eighth network call, no retry, and no silent truncation occurred.
Estimated new API charge $0.111566; total ledger estimate$0.113615,
unresolved reserve$0.08. These are usage-based estimates, not provider invoices.

The agent inspected both diffs, deployment mappings, runtime, database, prices,
source and traces. It used all permitted3 retrievals per turn. Raw document-line
envelopes and accumulated tool history exhausted the wire limit before the nominal
10-turn final-report gate. Root cause: harness failed to reserve terminal headroom.

Diagnosis accuracy, false blame and mitigation quality are unscored: no final answer.
This is neither an ordinary-model reasoning failure nor evidence for ARIA.
Fix terminal headroom with offline tests; preserve this run unchanged. Any new
pilot must use the revised harness for BOTH arms and be labeled development data.
