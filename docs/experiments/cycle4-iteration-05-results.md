# Iteration 5: feature-flag capture admitted

The corrected local run reproduces baseline, flag-induced failure and recovery.
This is one development scenario, not 18 independent incidents or an agent result.

Question: was iteration 4's ineffective injection a model/hypothesis failure or a
runtime configuration problem? Container-side inspection found an empty bind mount:
the previous path was outside Colima's shared folders. A flagd v1 evaluation probe
worked on the original configuration. An SDK upgrade was therefore not justified.

Implementation: use a new per-run folder inside the existing shared benchmark
directory; compare container-visible configuration bytes before deployment and each
transition. Do not change the VM's sharing scope or overwrite iteration 4.

Validation: 11 selected capture/contract tests passed; 2 additional admission tests
passed. Independent audit: all 18 sampled requests satisfy expected response,
catalog runtime identity and expected presence/absence of the flag-error trace.
Target fails with HTTP500 only during the flag phase; control remains HTTP200 with
correct prices. Baseline and recovery prices are correct. Catalog image/instance
and database snapshots remain stable. Original flag mount restored; VM stopped.

Artifacts: `experiments/runs/cycle4-iteration5-flag-journey-v1/`, especially
`phases.json`, `status.json`, `independent-admission.json` and frozen `runner.py`.
Reproduce the independent checks through `scripts/audit_cycle4_flag_capture.py`
(its output is exclusive-create to prevent overwriting existing results).

Decision: admit as a positive integration control. The error explicitly names the
flag, so success is not a hard reasoning result. Researcher-controlled recovery is
not agent-executed remediation. No API spend. Next: inspect evidence boundaries
and case difficulty before deciding whether a paid comparator is informative.
