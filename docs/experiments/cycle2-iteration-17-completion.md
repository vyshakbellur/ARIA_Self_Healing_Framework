# Iteration17 completion

Created observation-only packet at
`experiments/runs/cycle2-iteration17-observation-packet-v1/packet.json`:
44,590 bytes, SHA256 d011f80a440f398a2fe448df8a05d1ba3d467e6eeb34cd03bcbf6b0226893d38.
Includes six native response bodies, DB rows, deployed image and matching selected
OTel spans. Excludes recovery, unrelated trace IDs, target/control labels, controller
and evaluator fields.67 tests passed in0.05s including cutoff, size, missing traces,
oracle/cohort mutation invariance and source/image mismatch/ambiguity rejection.
Testing-strategy skill guided these negative boundary tests.

Verified local build record binds deployed image to archived source hash separately.
Source and architecture retrieval availability was not recorded historically;
therefore neither was backdated into this packet. This is not the full-context input
needed for the scientific comparison. No inference, deployment or efficacy result.

Provenance limitations are explicit in audit.json: source URIs identify normalized
derived records (not original raw byte spans), raw inputs are hashed in audit,
phase capture time upper-bounds DB/image observation times and availability.
Spans omit attributes/events/links and coverage is partial; logs/metrics not included.
The host projection is trusted, not a sandbox for arbitrary model filesystem access.
Model must receive packet only, never audit or full experiment directory.

Next: implement a source/architecture acquisition manifest with actual retrieval
timestamps and raw source pointers, then construct a clearly retrospective replay
with an explicit later investigation cutoff while retaining fault-window selection.
Do not imply code was unavailable in the real incident: only historical retrieval
metadata is absent. Audit code/intent leakage, context size and source completeness
before bounded inference; avoid another live capture solely to manufacture metadata.
VM stays stopped, zero local inference calls.17/25 substantive iterations completed.
