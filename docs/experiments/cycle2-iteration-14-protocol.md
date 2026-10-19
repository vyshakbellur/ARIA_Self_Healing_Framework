# Cycle 2 iteration 14 protocol

Use recorded baseline/mutant catalog image IDs in new Compose overrides over existing
isolated lab. No database writes, flag edits, inference or volume deletion. Ollama must
be unloaded. Target OLJCESPC7Z (USD101.96), control L9ECAV7KIM (USD21.95); validate
actual DB rows rather than assume seed unchanged. Explicit currencyCode=USD avoids
conversion. Three requests per product per phase, preserve all sampled responses.

Readiness: up to30 two-second polls for HTTP200 control; record polls separately.
No price-based retries. Sample baseline, mutant, restored baseline; expect HTTP200
throughout, target units101->10100->101 and unchanged nanos/control. Inspect running
image equality each phase, capture request trace IDs and complete telemetry lines.
Finally restore baseline image and stop VM at turn end. Record cleanup failures.
Collection/recovery test only, not model diagnosis or human benefit. Failures retained.
