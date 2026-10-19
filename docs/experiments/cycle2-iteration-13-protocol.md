# Cycle 2 iteration 13 protocol

Automate exact Go-event gate on preserved unit-only v2 logs: all five baseline and
recovery subtests pass; only boundary/target fail in mutant, package exits expected.
Reject missing/duplicate outcomes and unrelated failures. Preserve vet limitation.
After gate, build baseline and mutant images from captured source with pinned builder
and existing pinned catalog runtime image, no live deployment. Record context/source
hashes, build logs and image IDs. No inference; VM sequential, stop after completion.
Test gate and harness container-name isolation before any build.
