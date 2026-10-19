# Engineering and research handoff — 2026-10-19

## Scope and verdict

This publishes accumulated source, tests, specifications and dated research notes
for collaboration. It does not claim manual review of all 50,000+ added lines.
No new model experiment or live repair was run. The code-review skill prioritized
boundary correctness; the documentation skill separated current setup from history.

## Deeper review findings

| Finding | Consequence | Disposition |
|---|---|---|
| Most research modules were untracked | A clone lacked the working implementation | Publish source, tests and small manifests together |
| Tests read ignored captures | Local passes did not guarantee clone reproducibility | Explicit missing-capture skips; present malformed artifacts still fail |
| Development extra omitted test dependencies | Clean installation could fail collection | Add pandas, numpy, scipy, PyYAML and pyarrow |
| Legacy YAML mutation matched leaf keys | Could change the wrong service setting | Disabled with safety tests in prior pass, included here |
| Output contract v1 validator is deliberately a no-op | Legacy decoding is not validation | Preserve frozen behavior; v2 and semantic checking must be selected deliberately |
| Metric aggregation skips rows lacking LLM-service field | Conditional accuracy can conceal unsuccessful attempts | Report attempted/evaluated/failed denominators; not a recovery metric |
| RevisionSource exposes only approved commits/paths | Not unrestricted repository investigation | No worktree fallback; host must review source for secrets |
| Deadline gate cannot cancel arbitrary backends | Late-result rejection is not process cancellation | Adapters must honor transport timeouts |
| Budget ledger still enforces $5 | Authorization raised to $10 is not implemented | Preserve spend/reservations; tested migration remains open |
| Valid reports can be factually wrong | Schema success does not authorize an action | Require independent functional recovery checks |

Full-file reading this pass: README, CONTRIBUTING, pyproject, .gitignore,
aria/experiments/paid_budget.py, aria/investigation/revision_source.py,
aria/investigation/output_contract.py, aria/investigation/deadline.py,
aria/investigation/operational_report.py, aria/benchmark/metrics.py,
tests/test_compact_replay.py, tests/test_price_snapshot.py,
tests/test_price_test_gate.py, tests/test_publication_artifacts.py,
tests/test_demo_provenance.py and docs/research/cycle5-final-handoff.md.
Container preparation was inspected partially. Campaign executors still need
review before live use; this is not production security certification.

## Reproduction boundaries

Offline installation/tests and synthetic CLI simulation are the supported handoff
entry point. Historical live replay requires ignored captures; there is not yet a
downloadable artifact release reconstructing every paper table. Historical notes
may link to local-only evidence. Do not fabricate replacements or count missing
evidence as a successful experiment.

Pinned upstreams recorded in scripts/notes:

- OpenTelemetry Demo: b74a7bc7bbe66099c61951f42b24dab8b6f02d18,
  used by scripts/prepare_container_benchmark.py for a reduced deployment.
- Coroot RCA Lab: 585c45a7bffdcfe5398776c171aad6ddac869931,
  recorded in docs/experiments/cycle5-iteration-16-results.md.
- RCAEval Python distribution: 1.6.0 in the optional benchmark extra.

Pinned source or image labels do not attest the running deployment. Consult per-run
identity manifests. External projects retain their own licenses.

## Local work

Follow the README quick start. For focused checks:

```sh
python -m pytest -q tests/test_revision_source.py tests/test_paid_budget.py tests/test_deadline.py tests/test_remediation_safety.py
python -m aria.cli simulate --scenario all --system portfolio
```

Historical container preparation expects Docker Compose and an exact upstream
checkout under repos/opentelemetry-demo-2.2.0. Inspect the script and dated campaign
instructions first: it generates configuration, not a one-command recovery study.
Do not point campaign tools at a production context. Cloud is not required here.

## Validation

Fresh staged-source export (no captures, separate virtual environment, Python
3.14.6 on macOS): **734 passed, 19 skipped in 28.67 seconds**. Skips comprise
15 unavailable historical capture/source checks, three optional RCAEval checks
and one unconfigured case-index check. This is an index export, not a remote clone.
The README recommends 3.11/3.12 for broader optional benchmark compatibility;
those interpreter versions were not independently revalidated in this pass.

Existing artifact-rich workspace: **752 passed, 1 skipped in 34.34 seconds**.
CLI timeout simulation and pip dependency consistency check also passed in the
fresh environment. Compileall and staged whitespace checks passed. Credential
pattern scanning is a precaution, not proof that all sensitive data is absent.
Software pass counts are not incident successes or publication-readiness evidence.

Remote status: the configured GitHub repository returns Repository not found
even with the authenticated owner's CLI. Publication requires a corrected URL,
restored access or approval to create a repository. No unrelated remote was used.
