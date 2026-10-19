# Cycle 2 iteration 4 completion

Implemented `executable_pair.py`: module-owned producer and validator implementations
run in a bounded isolated Python subprocess. Captured stdout, source snapshots and
an explicit pre-authored business requirement pass through incident_snapshot v1.
Host capture timestamps and content-hash revisions are explicit; these are not
production timestamps or Git deployment identities.

Both bad upstream data and an inverted downstream predicate produce the same
rejected response. The appropriate repair recovers the journey, replacing the
already-correct component does not, and bypassing validation accepts bad data but
fails the independent business invariant. Private assertions remain outside the
visible packet; exact executed source content is hash-checked in tests.

Validation: 66 focused tests passed (executable pair, snapshot, envelope, prior
mechanism control). No model calls, VM actions, frozen-result modifications or
external accuracy claims. This is a synthetic single-process mechanism control,
not two networked microservices, a real upgrade or public benchmark replication.
The oracle uses simple independently expressed assertions, not an LLM judge.

Next: persist a versioned development capture and connect it to a bounded diagnostic
runner with label-separated scoring. Before inference, run the declared runtime smoke
gate; do not mistake these deterministic recovery assertions for model performance.
Then migrate the mechanism to the existing observable demo rather than inflating
synthetic fixture count. Further validity work includes actual deployed image/repo
identity and independent reproduction of the fault in that system.
