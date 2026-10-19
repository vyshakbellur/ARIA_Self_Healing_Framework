# ARIA: return to incident investigation and verified recovery

Updated 2026-10-18. This is a prospective plan, not new experimental results.

## The actual question

Can an LLM-assisted workflow help reach a correct, safe resolution of a running
application incident? Start with executable recovery, not a new taxonomy of
evidence packets. Human time savings require a separate human study.

D01 is our development-case identifier for code-induced catalog price corruption;
it is not an external benchmark name. The four proposed ordinary-agent pilot
cells were two incidents (price corruption, PostgreSQL lock) crossed with full
and restricted evidence. They are not four independent incidents or completed runs.
That access-focused matrix is deferred while the end-to-end foundation is tested.

## What to reuse, and what is not new

| Prior work | Established overlap | Consequence for ARIA |
|---|---|---|
| [AIOpsLab](https://github.com/microsoft/AIOpsLab) | Deployment, fault injection, workload, telemetry and interactive agent evaluation | Prefer an adapter to rebuilding a benchmark platform |
| [PRAXIS](https://arxiv.org/abs/2512.22113) | Program analysis combined with observability for RCA | Logs plus code context alone are not a new contribution |
| [EviRCA](https://arxiv.org/abs/2609.19825) | Evidence extraction separated from reasoning | Evidence packaging alone is not sufficient differentiation |
| [MicroRemed](https://github.com/LLM4AIOps/MicroRemed) | Microservice remediation benchmark and agent work | Measure functional recovery; do not claim diagnosis-to-action is new |

These are overlap checks, not a completed line-by-line audit of upstream code.
Historical local notes: `docs/research/cycle5-final-handoff.md` and
`docs/research/recovery-gap-research-2026-10-05.md`. Earlier selected cases did not
establish ARIA superiority. Neither those null results nor one lock incident
justify a universal claim about LLM incident response.

## Smallest useful study

1. Reuse a pinned public microservice application locally first. Assess AIOpsLab
   compatibility before adding a second deployment stack. Existing catalog/DB
   captures are development inputs, not held-out evaluation. A custom CRUD app
   is acceptable for smoke tests but cannot be the only efficacy evidence.
2. Admit six development incidents spanning code regression, configuration,
   database contention, downstream failure, resource pressure and feature flags.
   Add healthy/no-action controls. Admission requires a reproducible healthy →
   faulty → recovered sequence on the same deployment, known deployed revisions,
   usable logs/metrics/traces, reset procedure and an independent recovery check.
   Reject or replace cases that do not satisfy these requirements.
3. Give an ordinary competent agent logs, runtime health, architecture, deployed
   source and Git history, plus scoped sandbox actions. Permit parallel tools.
   Hide the fault injection label and recovery answer; retain legitimate change
   history. Use identical access, model and budgets for matched comparisons.
4. Inspect every trajectory: evidence acquired, rejected hypotheses, attributed
   commit/configuration, proposed action, executed action and recovery outcome.
   Distinguish transport failures, implementation defects and reasoning errors.
5. Only then choose ONE intervention addressing a repeated failure. Candidate:
   require the agent to state and test an action's recovery prediction before
   declaring success. Verification itself is not claimed novel; its incremental
   effect over existing agent verification must be demonstrated or abandoned.
6. Freeze the implementation and evaluation specification. Test on unseen
   incident families and another application before making general claims.

Primary outcome: fraction of incidents functionally recovered without safety
violations within a fixed action/time budget. Report unsuccessful runs, unsafe
actions, regressions, cost and time to independently verified recovery. HTTP 200
alone does not verify correct prices or persisted data. Report diagnosis and
commit attribution separately from repair. Repetitions are not independent new
incidents: pair comparisons and cluster uncertainty by incident; use exploratory
descriptive results until coverage supports inferential claims.

Publication decision: a reproducible benchmark/failure-analysis contribution may
be useful even without superiority. A new-method claim needs held-out improvement
over strong baselines and comparison with existing verification approaches.
Do not promise publication readiness based on test count or a cloud deployment.

## Repository navigation and cleanup policy

| Location | Role / status |
|---|---|
| `aria/cli.py`, `aria/config/`, `aria/layers/` | Original synthetic demonstration and heuristic pipeline; not live incident recovery |
| `aria/investigation/` | Research evidence, replay, source-context and evaluation components; reuse selectively |
| `aria/experiments/` | Experiment controls, including paid-budget ledger logic |
| `tests/` | Software regression tests; counts are not incident success rates |
| `scripts/` | Campaign-specific runners/checkers; inspect before executing |
| `experiments/` | Historical captures, outputs and external dependencies; preserve |
| `aria_paper/` | Historical manuscript drafts; not the current validated claim set |
| `docs/research/` | Dated investigation notes, not all current instructions |

Organize by navigation first. Do not mass-move modules or delete data while scripts
still refer to their paths. No cloud deployment, paid model run, artifact deletion
or rewrite of frozen results was performed in this cleanup. The authorized API cap
is cumulative $10, but the legacy ledger still enforces $5; migration requires
tests and must preserve prior spend/reservations.

## Audit coverage and findings

This is the first focused audit pass, NOT an every-line repository audit. Inventory
found 301 Python files under `aria`, `scripts`, and `tests` before adding the
new safety regression test file. Reviewed full files in this pass:
`aria/cli.py`, `aria/layers/remediation.py`,
`aria/investigation/executable_pair.py`, `aria/investigation/local_probes.py`,
`aria/investigation/pilot_library.py`, `aria/experiments/paid_budget.py`,
`tests/test_live_action_interface.py`, `README.md`, `pyproject.toml`.

- Fixed: legacy YAML edits matched leaf keys globally and could mutate the wrong
  service setting; the deprecated writer now raises before any filesystem access.
- Fixed: unverified scaling/circuit-breaker suggestions no longer authorize
  auto-application. Timeout rationale no longer fabricates p95/SLA evidence;
  zero traffic no longer establishes a feature flag's value.
- Fixed documentation: self-healing/publication claims are qualified, historical
  scores labelled, and the active study has a single entry point.
- Remaining: review all source/replay loaders, action executors, scoring and runner
  paths; reconcile manuscript tables; unify experiment configuration only after
  identifying reusable paths. Other heuristic recommendations still need evidence
  validation. Passing unit tests does not close these review items.

The code-review/tech-debt skills prioritized safety over structural churn;
documentation/testing-strategy guidance separates plans, tests and outcomes.

Validation on 2026-10-18: `.venv/bin/python -m pytest -q` completed with
752 passed and 1 skipped in 29.78 seconds, including 14 new safety regression
tests. This is software validation, not a new model/incident evaluation.
