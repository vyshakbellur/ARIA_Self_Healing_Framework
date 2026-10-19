# Cycle 2 iteration 13 completion

18 focused gate/provenance/container tests passed. Strict Go-event validation accepts
baseline5pass/mutant3pass2fail/recovery5pass and rejects missing/duplicate outcomes or
build failures. Container naming rejects archive-member names, covering the prior bug.

Built two images from recorded source contexts with pinned builder and runtime bases.
Artifacts: `experiments/runs/cycle2-iteration13-price-images-v1` contains gate results,
contexts, source/context hashes, copied builder script, build logs and image inspections.

- Baseline: `sha256:ea8bb73cfd3975c074091f1704668ec5452b32c542818b707398db299ea4987f`
- Mutant: `sha256:7ab1f6335e9b1deca09e98a2389604992f52011dbdab3aedb8a423cb017e6eed`

Both builds exited0, retaining user65532 and catalog entrypoint. This records a local
source-to-build chain, not signed reproducible-build attestation or running-container
identity. No live replacement, inference, or earlier-artifact/source modification.
Go build does not clear the unresolved upstream vet finding. VM stopped; images and
prior containers retained, no user data removed.

Next: predeclare live baseline/mutant/restored-baseline price journey with new Compose
overrides using explicit image IDs. Inspect running identity, database prices, disabled
fault flags, target/control USD responses and request-correlated traces. Restore baseline
in finally, retain startup/recovery failures and stop VM. Only then construct a model
packet with timestamped observations and separate evaluator labels. No user-benefit
or diagnosis-quality claim follows from these successful builds.
