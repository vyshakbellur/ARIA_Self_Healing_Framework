# Cycle 2 iteration 10 protocol

Offline integration audit of existing digest-locked observable demo. No inference,
VM startup, image pulls or modification of upstream/frozen captures. Verify Compose
image identities against archived inspection records, distinguish claimed OCI revision
from verified build provenance, and identify explicit fault-controller hints in source.
Generate a new audit artifact. Tests reject missing/mismatched/non-digest images and
never promote matching labels to source verification. Select a prospective replacement
mechanism with business recovery assertions, without claiming it already ran.
