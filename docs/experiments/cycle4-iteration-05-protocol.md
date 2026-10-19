# Iteration5: isolate and correct the VM file-visibility failure

Read-only evidence: all30fault-target attempts were HTTP200 with unchanged price;
34 contemporaneous flag events report PROVIDER_NOT_READY. Pinned provider v0.3.1
reads FLAGD_HOST/PORT and uses RPC8013. Current flagd responds to a direct v1 boolean
evaluation with HTTP200 false/off, whereas v2 returns404. No SDK upgrade is justified.

Discriminating test: mount the iteration4 per-run flag directory into an existing
frontend image and read its contents. Host lists demo.flagd.json; container lists
an empty directory and returns ENOENT. Colima config shares only public original
repo and experiments/local-benchmark, not experiments/runs. The VM path outside the
share is an empty root-owned directory. This explains failed flag configuration
visibility; old flagd container logs were lost on recreation, so don't invent them.
An initial probe failed because node was not on PATH; inspected entrypoint and used
/nodejs/bin/node. All debug containers were --rm, no pulls or paid calls.

Fix: new per-run directory inside existing shared local-benchmark root, no broader
host mount. Validate path boundary and compare container-visible content digest
before deployment and after each flag transition. Capture failure telemetry/logs
before restoring flagd. Preserve iteration4 artifacts unchanged.

Fresh iteration5 capture retains the same baseline/fault/recovery acceptance criteria:
3target/3control each phase, stable source image and database, explicit flag-error
span evidence, recovery verified independently.90s dwell/phase. Wrapper stops VM;
finally restores original mount. This is a diagnosed repair experiment, not a blind
retry. Admit only if independent business/trace audit passes; no agent inference yet.
