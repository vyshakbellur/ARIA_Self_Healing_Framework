# Cycle 2 iteration 10 completion

Offline observable-demo audit artifact: `cycle2-iteration10-provenance.json`.
All22 configured image digests match archived inspection records. **Zero source
builds are verified** by those records; zero matching checkout-revision claims were
found. This means provenance is unestablished, not that images contain wrong code.
Upstream checkout was clean. Digest immutability and a source release tag do not
establish that the deployed binary was built from that checkout. Live runtime was
not inspected or started.14 provenance/container-contract tests passed.

Leakage finding: product-catalog/main.go GetProduct explicitly emits “Error: Product
Catalog Fail Feature Flag Enabled” when the supplied fault flag fires. Preserve the
earlier flag-smoke evidence as collection/recovery validation; do not promote it to
a challenging code-diagnosis dataset or silently redact it and claim unchanged inputs.

Selected prospective replacement: controlled catalog price-unit mapping regression
in parseProductRow, with database seed held constant and an unaffected product as
control. The actual pinned source reads price_units/price_nanos from PostgreSQL,
maps them to PriceUsd, and frontend ProductCatalog.service applies currency conversion
before the product API emits200. This provides a silent wrong-result journey, unlike
the obvious flag-error case. The defect is to be authored for the lab, not alleged
as an upstream bug. No mutation or deployment has yet occurred.

Implementation gate for next iteration: create an isolated source copy/worktree
from pinned revision, record exact baseline and patch hashes, build only the changed
service with captured build inputs/image ID, and verify its runtime image identity.
No label alone should mark source_build_verified. First inspect available Go/build
dependencies and disk/resource feasibility. Do not overwrite the upstream checkout.

Required independent assertions: database price unchanged; targeted returned USD
units/nanos match predeclared price contract at baseline, diverge under mutation,
and recover after revert; control product remains correct; same-currency conversion
is accounted for. Capture request-correlated traces and application logs plus source
and actual deployed identity. Inspect list/detail consistency and distinguish catalog
mapping from frontend conversion as competing explanations. Define an innocent
change control and keep fault-controller metadata outside model access.

No model calls or new diagnosis scores. These are source inspection and test-plan
findings, not executed fault results. No VM/image/source data was destroyed or changed.
