# Cycle4 iteration4: configuration fault and undeployed-code decoy

Keep the Git-backed baseline catalog image fixed. Toggle upstream productCatalogFailure
in a per-run read-only mounted directory, never editing the original flag file.
The recent price-conversion commit remains in history but is not deployed.
This tests admission of a distinct no-code cause, not model efficacy or novelty.

Capture baseline/fault/recovery,3target+3control requests each after bounded convergence;
preserve transition failures. Expect target HTTP500 under flag and controls HTTP200;
verify explicit catalog flag-error spans independently rather than infer cause from
status alone. Capture runtime/data before and after, source records, exact flags,
request traces/bodies, logs and metrics with90s export dwell per phase.
No DB writes, image build, local inference or paid API call. Two offline flag tests
passed; read-only compose mount inspected. Fixed unique output, no retries.

Finally restore original flagd mount and verify unchanged original bytes; wrapper
stops VM. Admission requires baseline/recovery successes, fault-target errors with
specific trace evidence, healthy controls, same baseline image and unchanged prices.
Command completion alone is not recovery. A failed convergence is retained as failure.
This explicit built-in fault is easy; use as no-code control, not novel diagnosis.
Do not expose phase labels, injection script or evaluator assertions to agents.
