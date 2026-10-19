# Iteration20: fresh Git-backed deployment validated

Capture: `experiments/runs/cycle3-iteration20-git-runtime-v1`.
Runner exited successfully; slot services and benchmark VM stopped.

- 12/12 sampled response-price and request-to-runtime identity checks pass.
- 12 in-window catalog logs join by exact trace/span IDs to both instances (6 each); no direct hostname on logs.
- 70 catalog metric points are in-window; 52 match the two captured instances (26 each). Exclude the other18 from this association.
- Source build records map image `ea8bb73...` to commit `eb3fd1f...`, and image `7ab1f633...` to `483280ca...`; runtime records contain those images.
- Runtime identity, database rows and feature flags remained stable across capture according to runner checks.

These are setup/observation checks, not12 independent incidents or agent successes.
Build cache reused identical images; new Git records do not make this independent replication.
Only one authored price-conversion defect exists, with an explicit synthetic commit message.
The capture supports an engineering pilot with real requests, telemetry, source and Git history;
it does not support publication-level accuracy, time-savings or novel-method claims.

Decision: stop repeating this fault. Use remaining iterations for a bounded ordinary-agent pilot,
failure analysis and campaign synthesis. Preserve the25-iteration cap.
