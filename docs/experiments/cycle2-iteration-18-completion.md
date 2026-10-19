# Iteration18 completion

Retrospective context bundle frozen at
`experiments/runs/cycle2-iteration18-source-replay-v1/packet.json`.
66,359 bytes; SHA2562c3e1c640c2e06e6f4fba47835848059c167ab1189398313d756481afa400ed5.
Actual acquisition cutoff2026-09-27T19:31:25.064889+00:00. Earlier observation
cutoff retained inside bundle; recovery remains excluded despite later acquisition.

Added whole deployed catalog main.go from hash-verified local build, whole pinned
frontend ProductCatalog service/gateway files and allowlisted Compose declarations.
Raw resource content hashes, private acquisition origins and timestamps recorded.
No injected regression tests, mutation diff filenames or build variant names enter
the model packet. Source itself remains untrusted data. The catalog's existing
flag implementation is legitimate source, not proof that flag activation caused
this incident. Requirements/change intent, previous source, logs and metrics are
not supplied. This is a selected-context development fixture, not full-repo access.

Assurance limits exposed to investigator: frontend source-to-image binding not
independently verified; current Compose declaration historical bytes not checked;
Compose startup dependencies are not runtime call edges. No signed build attestation.
Source retrieval occurs now, not falsely backdated.69 tests passed in0.05s across
resource/cutoff/hash/duplicate/size checks and existing packet/envelope suites.
Testing-strategy skill guided negative acquisition-boundary tests.

No inference or VM startup. No accuracy gain or mitigation efficacy claimed.
Next: freeze a bounded matched-access development diagnostic pilot, with explicit
context-budget handling before calls.66KB is not a token count and cannot be assumed
to fit8192 tokens. Prefer generic bounded resource retrieval/compaction with source
pointers, identical access in both arms, not hand-selected fault lines. Predeclare
smoke/runtime gates and preserve failures. Do not repeat a12B timeout blindly.
18/25 completed; seven iterations remain and publication-scale confirmation is
not guaranteed within this cap.
